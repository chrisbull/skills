#!/usr/bin/env python3
"""Draft or refresh the skill catalog (catalog/*.toml) from the live inventory.

Run with `python3 -I generate.py [--only SOURCE] [--force] [--dry-run] [--limit N] [--jobs N]`.

For each inventory item:
  - locked = true in the catalog            -> entry left exactly as written
  - new, or source_hash changed, or --force -> description fields drafted by Haiku
  - otherwise                               -> description fields kept as they are
                                               (hand edits survive); only the
                                               mechanical fields (visible, invoke...)
                                               are refreshed from the inventory
Catalog entries whose skill is gone are dropped unless locked.

Haiku runs through the Claude Code CLI (`claude -p --model haiku`), ~8 skills per
call, up to --jobs calls at once. A batch that fails validation is retried once,
then split in half until single skills fail on their own.
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import re
import subprocess
import sys
sys.dont_write_bytecode = True
import time
import tomllib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inventory import inventory, read_text, split_frontmatter  # noqa: E402

CATALOG_DIR = os.path.join(
    os.path.expanduser(os.environ.get("SKILL_CATALOG_DIR", "~/.config/skill-catalog")), "catalog")
BATCH = 8
BODY_LINES = 60
BODY_CHARS = 3500
TAG_ROOTS = ["design", "mobile", "web-stack", "engineering", "writing", "research", "agents", "ops", "other"]
MECHANICAL = ["source", "visible", "model_invocable", "invoke_type", "invoke", "slash"]
DRAFTED = ["name", "summary", "use_when", "triggers", "not_for", "examples", "tags"]
FIELD_ORDER = ["id", "name", *MECHANICAL, "summary",
               "use_when", "triggers", "not_for", "examples", "tags", "locked", "source_hash"]
LIMITS = {"use_when": (2, 5), "triggers": (4, 12), "not_for": (0, 3), "examples": (2, 4)}

CLAUDE_CMD = [
    "claude", "-p", "--model", "haiku", "--output-format", "json",
    "--tools", "", "--no-session-persistence", "--disable-slash-commands",
    "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
    "--setting-sources", "", "--settings", '{"disableAllHooks":true}',
]

SYSTEM_PROMPT = """You write catalog entries that help a prompt-matching hook suggest the right Claude Code skill.
You output strict JSON only: no prose, no markdown fences.

The user is a design-focused product engineer. Their stack: TypeScript, React, Next.js, Expo / React Native, Vercel.
Write triggers and examples the way this person would actually type a request to Claude, in plain words
("make this page load faster", "the modal looks off on iPhone"), not jargon copied from the skill's title.

For each skill, return an object with exactly these keys:
- "id": copied unchanged from the input
- "name": short human label, 2-5 words, Title or sentence case
- "summary": one plain sentence, at most 100 characters (hard limit 120), saying what it does
- "use_when": 2-5 concrete situations where this skill is the right pick
- "triggers": 4-12 short words or phrases (1-4 words each) a user would type that signal this skill; lowercase unless a proper noun; include everyday synonyms
- "not_for": 0-3 short notes that separate this skill from near-duplicates or tempting wrong uses (name the better alternative when obvious, e.g. "React Native apps (use the mobile skill)")
- "examples": 2-4 realistic user prompts, first person, as typed into a chat
- "tags": 2-5 lowercase tags; the FIRST tag must be one of: design, mobile, web-stack, engineering, writing, research, agents, ops, other

Tag guide: design = UI, visual, motion, brand, accessibility; mobile = iOS, Swift, Expo, React Native; web-stack = TypeScript/React/Next/Node/DB/deploy code;
engineering = process (planning, review, debugging, testing, git, refactoring) and non-web languages; writing = prose, docs, copy, prompts;
research = web research, scraping, data gathering; agents = agent orchestration, Claude Code harness, skills, memory, MCP; ops = infra, CI, cloud, security ops, money/business ops;
other = anything else.

Return a JSON array with one object per input skill, in the same order."""


# ------------------------------------------------------------------ TOML out
def toml_str(s: str) -> str:
    out = ['"']
    for ch in s:
        o = ord(ch)
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\t":
            out.append("\\t")
        elif ch == "\r":
            out.append("\\r")
        elif o < 0x20 or o == 0x7F:
            out.append(f"\\u{o:04x}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def toml_value(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, str):
        return toml_str(v)
    if isinstance(v, list):
        return "[" + ", ".join(toml_value(x) for x in v) + "]"
    raise TypeError(f"unsupported TOML value: {v!r}")


def entry_toml(e: dict) -> str:
    keys = [k for k in FIELD_ORDER if k in e] + sorted(k for k in e if k not in FIELD_ORDER)
    lines = ["[[skill]]"]
    for k in keys:
        if e[k] is None:
            continue
        key = k if re.fullmatch(r"[A-Za-z0-9_-]+", k) else toml_str(k)
        lines.append(f"{key} = {toml_value(e[k])}")
    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------ TOML in
def load_catalog_file(path: str) -> dict[str, tuple[dict, str]]:
    """id -> (parsed entry, raw [[skill]] block text). Raw text lets locked
    entries be written back byte for byte, comments included."""
    text = read_text(path)
    tomllib.loads(text)  # fail loudly on a broken file rather than overwrite it
    parts = re.split(r"(?m)^(?=\[\[skill\]\]\s*$)", text)
    out = {}
    for part in parts:
        if not part.lstrip().startswith("[[skill]]"):
            continue
        entries = tomllib.loads(part).get("skill", [])
        if entries and entries[0].get("id"):
            out[entries[0]["id"]] = (entries[0], part.rstrip("\n") + "\n")
    return out


def file_for(source: str) -> str:
    return "plugins" if source.startswith("plugin:") else source


# ------------------------------------------------------------------ Haiku
def skill_payload(it: dict) -> dict:
    fm, body = split_frontmatter(read_text(it["file"]))
    lines = [l for l in body.strip().splitlines()][:BODY_LINES]
    excerpt = "\n".join(lines)
    if len(excerpt) > BODY_CHARS:
        excerpt = excerpt[:BODY_CHARS] + "\n[...]"
    return {
        "id": it["id"],
        "skill_name": fm.get("name") or it["name"],
        "source": it["source"],
        "kind": "command" if "/commands/" in it["file"] else "skill",
        "description": fm.get("description", ""),
        "body_excerpt": excerpt,
    }


def parse_json_array(text: str):
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    start, end = text.find("["), text.rfind("]")
    if start < 0 or end < start:
        raise ValueError("no JSON array in reply")
    return json.loads(text[start:end + 1])


def clean_list(v, field: str) -> list[str]:
    if not isinstance(v, list):
        raise ValueError(f"{field} is not a list")
    items, seen = [], set()
    for x in v:
        if not isinstance(x, str):
            continue
        x = " ".join(x.split())
        if x and x.lower() not in seen:
            seen.add(x.lower())
            items.append(x)
    lo, hi = LIMITS.get(field, (0, 99))
    if len(items) < lo:
        raise ValueError(f"{field} has {len(items)} items, needs {lo}")
    return items[:hi]


def validate(obj: dict) -> dict:
    if not isinstance(obj, dict):
        raise ValueError("entry is not an object")
    name = " ".join(str(obj.get("name", "")).split())
    summary = " ".join(str(obj.get("summary", "")).split())
    if not name or not summary:
        raise ValueError("missing name or summary")
    tags = [t.lower().strip().replace(" ", "-") for t in obj.get("tags", []) if isinstance(t, str) and t.strip()]
    if not tags:
        raise ValueError("no tags")
    if tags[0] not in TAG_ROOTS:
        root = next((t for t in tags if t in TAG_ROOTS), "other")
        tags = [root] + [t for t in tags if t != root]
    tags = list(dict.fromkeys(tags))[:5]
    return {
        "name": name,
        "summary": summary,
        "use_when": clean_list(obj.get("use_when"), "use_when"),
        "triggers": clean_list(obj.get("triggers"), "triggers"),
        "not_for": clean_list(obj.get("not_for", []), "not_for"),
        "examples": clean_list(obj.get("examples"), "examples"),
        "tags": tags,
    }


def call_haiku(batch: list[dict]) -> dict[str, dict]:
    payload = [skill_payload(it) for it in batch]
    prompt = ("Write catalog entries for these skills. Input JSON:\n"
              + json.dumps(payload, ensure_ascii=False, indent=1))
    proc = subprocess.run(CLAUDE_CMD + ["--system-prompt", SYSTEM_PROMPT], input=prompt,
                          capture_output=True, text=True, timeout=600)
    if proc.returncode != 0:
        raise RuntimeError(f"claude exited {proc.returncode}: {(proc.stderr or proc.stdout)[:300]}")
    reply = json.loads(proc.stdout)
    if reply.get("is_error"):
        raise RuntimeError(f"claude error: {str(reply.get('result'))[:300]}")
    arr = parse_json_array(reply.get("result", ""))
    if not isinstance(arr, list):
        raise ValueError("reply is not a list")
    want = [it["id"] for it in batch]
    by_id = {o.get("id"): o for o in arr if isinstance(o, dict)}
    if len(by_id) != len(want) and len(arr) == len(want):
        by_id = {w: o for w, o in zip(want, arr)}  # ids mangled but order kept
    out = {}
    for w in want:
        if w not in by_id:
            raise ValueError(f"reply missing {w}")
        out[w] = validate(by_id[w])
    return out


def hard_cut(s: str) -> str:
    """Last resort: cut at a word boundary under 120 chars, marked with an ellipsis."""
    cut = s[:119]
    return (cut[:cut.rfind(" ")] if " " in cut else cut).rstrip(",;:. ") + "\u2026"


def shorten_summaries(out: dict[str, dict]) -> None:
    """Haiku sometimes overshoots the 120-char summary limit. Ask it to
    rewrite just those summaries; never chop a sentence mid-thought unless
    that call fails too."""
    long_ = {i: e["summary"] for i, e in out.items() if len(e["summary"]) > 120}
    if not long_:
        return
    prompt = ("Rewrite each summary as one plain sentence of at most 100 characters, keeping its meaning. "
              "Return a JSON array of {\"id\", \"summary\"} objects, same order.\n"
              + json.dumps([{"id": i, "summary": s} for i, s in long_.items()], ensure_ascii=False))
    try:
        proc = subprocess.run(CLAUDE_CMD + ["--system-prompt", "You output strict JSON only."],
                              input=prompt, capture_output=True, text=True, timeout=300)
        arr = parse_json_array(json.loads(proc.stdout).get("result", ""))
        fixed = {o["id"]: " ".join(str(o["summary"]).split()) for o in arr if isinstance(o, dict) and "id" in o}
    except Exception:  # noqa: BLE001
        fixed = {}
    for i, s in long_.items():
        new = fixed.get(i, "")
        out[i]["summary"] = new if 0 < len(new) <= 120 else hard_cut(s)


def run_batch(batch: list[dict], failed: list[tuple[str, str]]) -> dict[str, dict]:
    """Try, retry once, then split. Single-skill failures are recorded."""
    err = None
    for _ in range(2):
        try:
            out = call_haiku(batch)
            shorten_summaries(out)
            return out
        except Exception as exc:  # noqa: BLE001 - any failure means retry/split
            err = exc
    if len(batch) == 1:
        failed.append((batch[0]["id"], str(err)[:200]))
        print(f"  FAILED {batch[0]['id']}: {err}", file=sys.stderr)
        return {}
    mid = len(batch) // 2
    print(f"  batch of {len(batch)} failed ({str(err)[:120]}); splitting", file=sys.stderr)
    out = run_batch(batch[:mid], failed)
    out.update(run_batch(batch[mid:], failed))
    return out


# ------------------------------------------------------------------ main
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", help="skillshare | omc | plugins | plugin:<name>")
    ap.add_argument("--force", action="store_true", help="redraft every unlocked entry")
    ap.add_argument("--dry-run", action="store_true", help="print the work list and counts, write nothing")
    ap.add_argument("--limit", type=int, default=0, help="draft at most N items this run")
    ap.add_argument("--jobs", type=int, default=6, help="parallel Haiku calls (default 6)")
    args = ap.parse_args()
    t0 = time.time()

    if args.only is not None and not re.fullmatch(r'(?:skillshare|omc|plugins|plugin:[\w.-]+)', args.only):
        ap.error('expected skillshare, omc, plugins or plugin:<name>')
    items = inventory()
    if args.only:
        items = [it for it in items
                 if it["source"] == args.only or file_for(it["source"]) == args.only]
    files = sorted({file_for(it["source"]) for it in items})
    if args.only and not items:
        files = [args.only if not args.only.startswith("plugin:") else "plugins"]

    existing: dict[str, dict[str, tuple[dict, str]]] = {}
    for f in files:
        path = os.path.join(CATALOG_DIR, f + ".toml")
        existing[f] = load_catalog_file(path) if os.path.exists(path) else {}

    work, reasons = [], {"new": 0, "changed": 0, "forced": 0}
    for it in items:
        old = existing[file_for(it["source"])].get(it["id"])
        if old and old[0].get("locked"):
            continue
        if not old:
            why = "new"
        elif old[0].get("source_hash") != it["source_hash"]:
            why = "changed"
        elif args.force:
            why = "forced"
        elif any(not old[0].get(k) for k in ("name", "summary", "triggers", "examples", "tags")):
            why = "changed"  # incomplete entry (e.g. an earlier failed draft)
        else:
            continue
        reasons[why] += 1
        work.append((why, it))
    if args.limit:
        work = work[:args.limit]

    inv_ids = {it["id"] for it in items}
    stale = [(f, i) for f, ents in existing.items() for i, (e, _) in ents.items()
             if i not in inv_ids and not e.get("locked")
             and (not args.only or e.get("source") == args.only or file_for(e.get("source", "")) == args.only
                  or args.only in ("plugins",))]

    print(f"inventory: {len(items)} items in {len(files)} file(s); "
          f"to draft: {len(work)} (new {reasons['new']}, changed {reasons['changed']}, forced {reasons['forced']}); "
          f"stale to drop: {len(stale)}", file=sys.stderr)
    if args.dry_run:
        for why, it in work:
            print(f"{why:8} {it['id']}")
        for f, i in stale:
            print(f"drop     {i}  ({f}.toml)")
        print(f"\n{len(work)} item(s) to generate, {len(stale)} stale to drop.")
        return 0

    drafted: dict[str, dict] = {}
    failed: list[tuple[str, str]] = []
    todo = [it for _, it in work]
    batches = [todo[i:i + BATCH] for i in range(0, len(todo), BATCH)]
    if batches:
        print(f"drafting {len(todo)} item(s) in {len(batches)} batch(es), {args.jobs} at a time", file=sys.stderr)
        with cf.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
            futs = {pool.submit(run_batch, b, failed): b for b in batches}
            done = 0
            for fut in cf.as_completed(futs):
                drafted.update(fut.result())
                done += 1
                print(f"  [{done}/{len(batches)}] {len(drafted)} drafted, {len(failed)} failed "
                      f"({time.time() - t0:.0f}s)", file=sys.stderr)

    os.makedirs(CATALOG_DIR, exist_ok=True)
    drop = set(stale)
    totals = {}
    for f in files:
        ents = existing[f]
        blocks: dict[str, str] = {}
        for it in items:
            if file_for(it["source"]) != f:
                continue
            old = ents.get(it["id"])
            if old and old[0].get("locked"):
                blocks[it["id"]] = old[1]
                continue
            entry = dict(old[0]) if old else {"id": it["id"]}
            for k in MECHANICAL:
                entry[k] = it[k]
            if it["id"] in drafted:
                entry.update(drafted[it["id"]])
                entry["source_hash"] = it["source_hash"]
            elif not old:
                continue  # draft failed for a new item: leave it out, retried next run
            entry.setdefault("not_for", [])
            entry["locked"] = bool(entry.get("locked", False))
            blocks[it["id"]] = entry_toml(entry)
        # Several plugins share one file. Only delete entries listed by the preview.
        for i, (_, raw) in ents.items():
            if i not in blocks and (f, i) not in drop:
                blocks[i] = raw
        text = (f"# skill-suggest catalog: {f}. Generated by generate.py; set locked = true on an\n"
                f"# entry to keep the generator from ever touching it.\n\n"
                + "\n".join(blocks[i] for i in sorted(blocks)))
        tomllib.loads(text)  # never write a file we can't read back
        path = os.path.join(CATALOG_DIR, f + ".toml")
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.replace(tmp, path)
        with open(path, "rb") as fh:
            totals[f] = len(tomllib.load(fh).get("skill", []))

    print(f"\ndone in {time.time() - t0:.0f}s: drafted {len(drafted)}, failed {len(failed)}, "
          f"dropped {len(stale)}", file=sys.stderr)
    for f, n in sorted(totals.items()):
        print(f"  {f}.toml: {n} entries", file=sys.stderr)
    for i, e in failed:
        print(f"  failed: {i}: {e}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
