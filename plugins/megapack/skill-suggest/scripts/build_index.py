#!/usr/bin/env python3
"""Compile the skill catalog (catalog/*.toml) into index.json for the suggest hook.

Usage: python3 -I build_index.py [--catalog-dir DIR] [--check]

The catalog dir is $SKILL_CATALOG_DIR, default ~/.config/skill-catalog.
index.json holds each entry's display fields plus a precomputed BM25 weight per
token, so the hook only has to sum weights for the prompt's tokens.
Warnings go to stderr; one bad entry never stops the build.
"""
import json
import math
import os
import re
import sys
import time

INDEX_VERSION = 3

# Field weights for the weighted bag of words (BM25 over one combined field).
FIELD_WEIGHTS = {
    "triggers": 3.0,
    "name": 2.5,
    "examples": 2.0,
    "use_when": 2.0,
    "summary": 1.5,
    "tags": 1.0,
}
BIGRAM_WEIGHT = FIELD_WEIGHTS["triggers"]  # bigrams come from trigger phrases
BM25_K1 = 1.2
BM25_B = 0.75

REQUIRED = ("id", "name", "summary", "invoke_type", "invoke")
INVOKE_TYPES = ("skill", "read", "slash")

# Keys allowed in config.toml [suggest] and their types. The default values live
# at the top of suggest.py. Overrides are stored in index.json so the hook never
# parses TOML on the hot path.
CONFIG_KEYS = {
    "low": float,
    "high": float,
    "gap": float,
    "ratio": float,
    "max_candidates": int,
    "norm_k": float,
}

STOPWORDS = frozenset("""
a an the and or but if then else of to in on for with at by from as into onto about
is are was were be been being am it its this that these those there here
i me my mine we us our you your he she they them their
can could would should will shall may might must do does did done doing
so just some any all each every more most very really also too than
what which who whom whose why how when where
please pls hey hi thanks thank ok okay
help want need like let lets get got go going make made use using
up out over not no yes one two
add app new thing stuff something
""".split())

_SPLIT = re.compile(r"[^a-z0-9]+")


def stem(w):
    """Light suffix stripping. Must be applied the same way to entries and prompts."""
    if len(w) <= 3 or w.isdigit():
        return w
    if w.endswith("ies") and len(w) > 4:
        w = w[:-3] + "y"
    elif w.endswith("ing") and len(w) > 5:
        w = w[:-3]
    elif w.endswith("ed") and len(w) > 4:
        w = w[:-2]
    elif w.endswith("ly") and len(w) > 4:
        w = w[:-2]
    elif w.endswith("es") and len(w) > 4 and (w[-3] in "sxz" or w[-4:-2] in ("ch", "sh")):
        w = w[:-2]
    elif w.endswith("s") and not w.endswith(("ss", "us", "is")):
        w = w[:-1]
    if len(w) > 3 and w[-1] == w[-2] and w[-1] not in "lsz":
        w = w[:-1]  # running -> runn -> run
    if len(w) > 3 and w.endswith("e"):
        w = w[:-1]  # make/making -> mak
    return w


def tokenize(text):
    """Lowercase, split on non-alphanumerics, drop stopwords, stem."""
    out = []
    for raw in _SPLIT.split(str(text).lower()):
        if not raw or raw in STOPWORDS or (len(raw) == 1 and not raw.isdigit()):
            continue
        out.append(stem(raw))
    return out


def bigrams(tokens):
    return [tokens[i] + "_" + tokens[i + 1] for i in range(len(tokens) - 1)]


def catalog_dir(override=None):
    d = override or os.environ.get("SKILL_CATALOG_DIR") or "~/.config/skill-catalog"
    return os.path.abspath(os.path.expanduser(d))


def source_stamps(cdir):
    """{relative path: mtime_ns} for every input of the index (catalog/*.toml + config.toml)."""
    stamps = {}
    cat = os.path.join(cdir, "catalog")
    try:
        names = sorted(n for n in os.listdir(cat) if n.endswith(".toml"))
    except OSError:
        names = []
    for n in names:
        try:
            stamps["catalog/" + n] = os.stat(os.path.join(cat, n)).st_mtime_ns
        except OSError:
            pass
    try:
        stamps["config.toml"] = os.stat(os.path.join(cdir, "config.toml")).st_mtime_ns
    except OSError:
        pass
    return stamps


def _as_list(v):
    if v is None:
        return []
    if isinstance(v, str):
        return [v]
    if isinstance(v, (list, tuple)):
        return [str(x) for x in v if isinstance(x, (str, int, float))]
    return []


def load_config(cdir, warn):
    """[suggest] overrides from config.toml only; defaults are merged at runtime."""
    cfg = {}
    path = os.path.join(cdir, "config.toml")
    if not os.path.exists(path):
        return cfg
    import tomllib
    try:
        with open(path, "rb") as f:
            data = tomllib.load(f)
    except Exception as e:  # noqa: BLE001
        warn(f"config.toml: cannot parse ({e}); using defaults")
        return cfg
    sect = data.get("suggest", {})
    if not isinstance(sect, dict):
        return cfg
    for key, kind in CONFIG_KEYS.items():
        if key not in sect:
            continue
        val = sect[key]
        try:
            cfg[key] = kind(val)
        except (TypeError, ValueError):
            warn(f"config.toml: [suggest] {key} = {val!r} is not a number; using the default")
    for key in sect:
        if key not in CONFIG_KEYS:
            warn(f"config.toml: unknown [suggest] key {key!r} ignored")
    return cfg


def _validate(entry, where, warn):
    if not isinstance(entry, dict):
        warn(f"{where}: not a table, skipped")
        return None
    missing = [k for k in REQUIRED if not str(entry.get(k) or "").strip()]
    if missing:
        warn(f"{where} (id={entry.get('id', '?')}): missing {', '.join(missing)}, skipped")
        return None
    itype = str(entry["invoke_type"]).strip()
    if itype not in INVOKE_TYPES:
        warn(f"{where} (id={entry['id']}): invoke_type {itype!r} is not one of {INVOKE_TYPES}, skipped")
        return None
    if not (_as_list(entry.get("triggers")) or _as_list(entry.get("examples"))):
        warn(f"{where} (id={entry['id']}): no triggers or examples, it will rarely match")
    if len(str(entry["summary"])) > 160:
        warn(f"{where} (id={entry['id']}): summary longer than 160 chars")
    return itype


def read_entries(cdir, warn):
    """Parse every catalog/*.toml. Returns valid entries; warns about the rest."""
    import tomllib
    cat = os.path.join(cdir, "catalog")
    try:
        names = sorted(n for n in os.listdir(cat) if n.endswith(".toml"))
    except OSError:
        warn(f"{cat}: catalog folder missing")
        return []
    entries, seen = [], {}
    for n in names:
        path = os.path.join(cat, n)
        try:
            with open(path, "rb") as f:
                data = tomllib.load(f)
        except Exception as e:  # noqa: BLE001
            warn(f"catalog/{n}: cannot parse ({e}), file skipped")
            continue
        skills = data.get("skill", [])
        if not isinstance(skills, list):
            warn(f"catalog/{n}: 'skill' is not an array of tables, file skipped")
            continue
        for i, entry in enumerate(skills):
            where = f"catalog/{n} [[skill]] #{i + 1}"
            eid = str(entry.get("id") or "").strip() if isinstance(entry, dict) else ""
            if eid and eid in seen:
                warn(f"{where}: duplicate id {eid!r} (first in {seen[eid]}), skipped")
                continue
            itype = _validate(entry, where, warn)
            if itype is None:
                continue
            seen[eid] = f"catalog/{n}"
            entry = dict(entry)
            entry["id"], entry["invoke_type"], entry["_file"] = eid, itype, n
            entries.append(entry)
    return entries


def _weighted_bag(entry):
    bag = {}
    for field, w in FIELD_WEIGHTS.items():
        for text in _as_list(entry.get(field)):
            for tok in tokenize(text):
                bag[tok] = bag.get(tok, 0.0) + w
    for phrase in _as_list(entry.get("triggers")):
        for bg in bigrams(tokenize(phrase)):
            bag[bg] = bag.get(bg, 0.0) + BIGRAM_WEIGHT
    return bag


def _negatives(entry, positive):
    """not_for phrases as token lists, minus tokens the entry also claims positively."""
    negs = []
    for phrase in _as_list(entry.get("not_for")):
        toks = sorted({t for t in tokenize(phrase) if t not in positive})
        if toks:
            negs.append(toks)
    return negs


def compile_index(cdir, warn=None):
    """Build the index dict in memory (does not write it)."""
    warnings = []

    def _warn(msg):
        warnings.append(msg)
        if warn:
            warn(msg)

    stamps = source_stamps(cdir)
    config = load_config(cdir, _warn)
    entries = read_entries(cdir, _warn)

    bags = [_weighted_bag(e) for e in entries]
    n = len(entries)
    lengths = [sum(b.values()) for b in bags]
    avgdl = (sum(lengths) / n) if n else 1.0
    df = {}
    for b in bags:
        for tok in b:
            df[tok] = df.get(tok, 0) + 1
    idf = {t: math.log(1.0 + (n - d + 0.5) / (d + 0.5)) for t, d in df.items()}

    out_entries = []
    for e, bag, dl in zip(entries, bags, lengths):
        norm = BM25_K1 * (1.0 - BM25_B + BM25_B * (dl / avgdl if avgdl else 1.0))
        weights = {t: round(idf[t] * tf * (BM25_K1 + 1.0) / (tf + norm), 4) for t, tf in bag.items()}
        out_entries.append({
            "id": e["id"],
            "name": str(e["name"]).strip(),
            "source": str(e.get("source", "")),
            "visible": bool(e.get("visible", False)),
            "model_invocable": e.get("model_invocable"),
            "invoke_type": e["invoke_type"],
            "invoke": str(e["invoke"]).strip(),
            "slash": str(e.get("slash", "") or ""),
            "summary": str(e["summary"]).strip(),
            "use_when": _as_list(e.get("use_when")),
            "not_for": _as_list(e.get("not_for")),
            "tags": _as_list(e.get("tags")),
            "locked": bool(e.get("locked", False)),
            "suggest": bool(e.get("suggest", True)),
            "t1": sorted({tk[0] for tk in (tokenize(p) for p in _as_list(e.get("triggers"))) if len(tk) == 1}),  # one-word triggers  # false: catalogued but never suggested
            "file": e["_file"],
            "w": weights,
            "neg": _negatives(e, bag),
        })

    return {
        "version": INDEX_VERSION,
        "built_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "stamps": stamps,
        "config": config,
        "n": n,
        "avgdl": round(avgdl, 3),
        "entries": out_entries,
        "warnings": warnings,
    }


def write_index(cdir, index):
    """Atomic write: temp file in the same folder, then rename."""
    import tempfile
    path = os.path.join(cdir, "index.json")
    fd, tmp = tempfile.mkstemp(prefix=".index.", suffix=".json", dir=cdir)
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(index, f, separators=(",", ":"))
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    return path


def main(argv):
    import argparse
    p = argparse.ArgumentParser(description="Compile the skill catalog into index.json.")
    p.add_argument("--catalog-dir", help="catalog folder (default $SKILL_CATALOG_DIR or ~/.config/skill-catalog)")
    p.add_argument("--check", action="store_true", help="validate only; don't write index.json")
    args = p.parse_args(argv)

    cdir = catalog_dir(args.catalog_dir)
    index = compile_index(cdir, warn=lambda m: print("warning: " + m, file=sys.stderr))
    if args.check:
        print(f"{index['n']} valid entries, {len(index['warnings'])} warnings (not written)")
        return 0
    if not os.path.isdir(cdir):
        print(f"error: {cdir} does not exist", file=sys.stderr)
        return 1
    path = write_index(cdir, index)
    print(f"wrote {path}: {index['n']} entries, {len(index['warnings'])} warnings")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
