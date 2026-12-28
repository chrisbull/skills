#!/usr/bin/env python3
"""UserPromptSubmit hook: suggest catalog skills that fit the prompt.

Reads the hook JSON on stdin, scores the prompt against index.json (BM25 over
weighted catalog fields), and prints at most one JSON object:
- no match            -> nothing
- one clear match     -> "single": suggest the allowed invocation
- several close ones  -> "choice": tell Claude to ask the user with AskUserQuestion

The hook is local. Only an explicit tuning request can enable the Haiku filter.

Never prints anything else, always exits 0. Off switches: SKILL_SUGGEST=off, or a
.skill-suggest-off file in the session's cwd.
"""
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

sys.dont_write_bytecode = True  # never write __pycache__ into the installed plugin
import build_index as bi  # noqa: E402
from inventory import invocation, split_frontmatter  # noqa: E402

# Defaults; $SKILL_CATALOG_DIR/config.toml [suggest] overrides low/high/ratio/max_candidates/norm_k.
LOW = 0.50          # below this normalized score a skill is ignored
HIGH = 0.58         # top skill at or above this (and no close runner-up) -> single
RATIO = 0.80        # runner-ups with raw >= RATIO * top raw count as close (-> choice)
MAX_CANDIDATES = 4  # local choice pool; only an explicit tuning test sends it to Haiku
NORM_K = 20.0       # normalized = raw / (raw + NORM_K): raw NORM_K scores 0.5
DEFAULTS = {"low": LOW, "high": HIGH, "ratio": RATIO, "max_candidates": MAX_CANDIDATES, "norm_k": NORM_K}
MAX_SHOWN = 3            # AskUserQuestion allows 4 options; one is "None — just do it"
NOT_FOR_PENALTY = 0.5    # each matched not_for phrase scales the score down by this much
NOT_FOR_MIN_FRAC = 0.5   # share of a not_for phrase's tokens that must appear to count
MAX_PROMPT_CHARS = 2000  # score only the start of long prompts (pasted logs add noise)
MIN_WORDS = 4
MIN_EVIDENCE = 2         # distinct matched words needed, unless a trigger phrase (bigram) matches
FOLLOWUP_MAX_WORDS = 8   # "sounds good, send it" style replies up to this length are skipped
# Text the harness or other tools inject as a "user" message; never a request to match.
HARNESS_PREFIXES = (
    "this session is being continued", "[orca:", "name this chat", "earlier conversation for context",
    "task (from the session", "caveat:", "now: ", "[request interrupted",
)
FOLLOWUP_STARTS = (
    "yes", "yep", "yeah", "sure", "ok", "okay", "sounds good", "looks good", "go ahead", "do it",
    "send it", "perfect", "great", "thanks", "thank you", "nice", "lgtm", "cool", "no,", "nope",
)
_STRIP = [
    re.compile(r"<pasted_content[^>]*>.*?</pasted_content>", re.S),
    re.compile(r"<pasted_content[^>]*>.*", re.S),        # unclosed paste: drop the rest
    re.compile(r"<([a-z][\w-]*)[^>]*>.*?</\1>", re.S),   # other injected <tag>...</tag> blocks
    re.compile(r"```.*?```", re.S),                      # code blocks
    re.compile(r'@"[^"]*"|@\S+'),                       # @file mentions
    re.compile(r"https?://\S+"),
    re.compile(r"\[Image #\d+\]"),
]


def clean_prompt(prompt):
    """The user's own words: drop pasted blocks, code, file mentions and URLs."""
    s = prompt
    for rx in _STRIP:
        s = rx.sub(" ", s)
    return s.strip()
LOG_MAX_BYTES = 5 * 1024 * 1024

HAIKU_MODEL = "claude-haiku-4-5"
HAIKU_URL = "https://api.anthropic.com/v1/messages"
HAIKU_TIMEOUT = 2.5

CONFIRM_WORDS = frozenset("""
yes yeah yep yup ya ok okay k sure go ahead do it that this please proceed continue
sounds good great perfect fine thanks thank you ty lgtm approved approve ship
all of them both and the first second third last one option number agreed correct
right exactly cool nice done next keep going y n no nope stop
""".split())

_WORD = re.compile(r"[A-Za-z0-9']+")


# ---------------------------------------------------------------- index

def load_index(cdir):
    """Load index.json; rebuild it in-process if any catalog input changed. None if no catalog."""
    if not os.path.isdir(cdir):
        return None
    path = os.path.join(cdir, "index.json")
    index = None
    try:
        with open(path) as f:
            index = json.load(f)
    except (OSError, ValueError):
        index = None
    if index is None or index.get("version") != bi.INDEX_VERSION or index.get("stamps") != bi.source_stamps(cdir):
        index = bi.compile_index(cdir)  # warnings stay inside the index, never printed here
        try:
            bi.write_index(cdir, index)
        except OSError:
            pass  # read-only catalog: use the in-memory index
    return index


def config_from(index):
    cfg = dict(DEFAULTS)
    cfg.update((index or {}).get("config") or {})
    return cfg


# ---------------------------------------------------------------- scoring

# Language/framework-specific skills only count when the prompt names that
# language: "add TDD" shouldn't surface the Rust or Kotlin TDD skills.
# key: words that mark an entry (in its id or name) -> words that unlock it in a prompt.
LANG_GATES = [
    ({"rust"}, {"rust", "cargo"}),
    ({"go", "golang"}, {"go", "golang"}),
    ({"cpp", "c++"}, {"cpp", "c++", "cmake"}),
    ({"kotlin", "ktor"}, {"kotlin", "ktor", "android"}),
    ({"java", "jpa", "mybatis", "springboot", "spring", "quarkus", "gradle"}, {"java", "spring", "springboot", "quarkus", "jpa", "gradle", "maven"}),
    ({"python", "django", "fastapi", "pytorch"}, {"python", "django", "fastapi", "pytorch", "pip", "py"}),
    ({"flutter", "dart"}, {"flutter", "dart"}),
    ({"csharp", "dotnet", "fsharp"}, {"csharp", "c#", "dotnet", ".net", "fsharp", "f#"}),
    ({"perl"}, {"perl"}),
    ({"laravel", "php"}, {"laravel", "php"}),
    ({"rails", "ruby"}, {"rails", "ruby"}),
    ({"vue", "nuxt", "nuxt4"}, {"vue", "nuxt"}),
    ({"angular"}, {"angular"}),
    ({"godot", "gdscript"}, {"godot", "gdscript"}),
]
LANG_PENALTY = 0.35   # score multiplier for a gated entry whose language isn't in the prompt
SHORT_N = 4           # prompts with fewer content words get a proportionally lower norm_k
_RAWWORD = re.compile(r"[a-z0-9+#.]+")


def _words(text):
    return set(w.strip(".") for w in _RAWWORD.findall(text.lower()))


def lang_gate(e):
    """Unlock words for this entry, or None if it isn't language-specific."""
    if "_gate" not in e:
        ws = _words(e["id"].replace("_", " ").replace("-", " ").replace(":", " ")) | _words(e.get("name", ""))
        unlock = set()
        for marks, keys in LANG_GATES:
            if ws & marks:
                unlock |= keys
        e["_gate"] = unlock or None
    return e["_gate"]


def query_tokens(prompt):
    toks = bi.tokenize(clean_prompt(prompt)[:MAX_PROMPT_CHARS])
    return set(toks) | set(bi.bigrams(toks))


def rank(index, prompt, norm_k=NORM_K):
    """All entries with a positive score, best first: [(norm, raw, entry, matched_tokens)]."""
    q = query_tokens(prompt)
    if not q:
        return []
    words = _words(clean_prompt(prompt)[:MAX_PROMPT_CHARS])
    n_content = len([t for t in q if "_" not in t])
    k = norm_k * min(1.0, max(n_content, 1) / SHORT_N)
    out = []
    for e in index.get("entries", []):
        if not e.get("suggest", True) or not eligible(e):
            continue
        w = e["w"]
        matched = [t for t in q if t in w]
        if not matched:
            continue
        if (not any("_" in t for t in matched) and len(matched) < MIN_EVIDENCE
                and not set(matched) & set(e.get("t1", []))):
            continue  # one shared word ("install", "theme") is not evidence
        raw = sum(w[t] for t in matched)
        penalty = 0.0
        for neg in e.get("neg", []):
            frac = sum(1 for t in neg if t in q) / len(neg)
            if frac >= NOT_FOR_MIN_FRAC:
                penalty += frac
        if penalty:
            raw *= max(0.2, 1.0 - NOT_FOR_PENALTY * penalty)
        gate = lang_gate(e)
        if gate and not (gate & words):
            raw *= LANG_PENALTY
        norm = raw / (raw + k)
        out.append((norm, raw, e, matched))
    out.sort(key=lambda r: (-r[0], r[2]["id"]))
    return out


def decide(ranked, cfg):
    """Return (decision, candidates) where decision is none | single | choice.

    Candidates are the top skill plus runner-ups scoring within `ratio` of it
    (raw BM25), so a clear winner stays single even when others pass `low`.
    """
    low, high, ratio = cfg["low"], cfg["high"], cfg["ratio"]
    pool_size = max(1, int(cfg["max_candidates"]))
    above = [r for r in ranked if r[0] >= low]
    if not above:
        return "none", []
    top_raw = above[0][1]
    close = [r for r in above if r[1] >= ratio * top_raw][:pool_size]
    if len(close) == 1:
        return ("single" if above[0][0] >= high else "choice"), close
    return "choice", close


# ---------------------------------------------------------------- skip rules

def skip_reason(prompt, cwd):
    if os.environ.get("SKILL_SUGGEST", "").strip().lower() == "off":
        return "env-off"
    if cwd and os.path.exists(os.path.join(cwd, ".skill-suggest-off")):
        return "cwd-off"
    p = prompt.strip()
    if not p:
        return "empty"
    if p[0] in "/!":
        return "command"
    low = p.lower()
    if low.startswith(HARNESS_PREFIXES) or "<trigger-context>" in low:
        return "injected"
    words = _WORD.findall(clean_prompt(p).lower())
    if len(words) < MIN_WORDS:
        return "short"
    if len(words) <= FOLLOWUP_MAX_WORDS and low.startswith(FOLLOWUP_STARTS):
        return "followup"
    if all(w.isdigit() or w.strip("'") in CONFIRM_WORDS for w in words):
        return "confirmation"
    return None


# ---------------------------------------------------------------- Haiku filter

def haiku_filter(prompt, candidates, api_key):
    """Ask Haiku which candidates genuinely fit. Returns a list of ids, or None on any failure."""
    import urllib.request
    lines = []
    for _, _, e, _ in candidates:
        line = f"- id: {e['id']}\n  name: {e['name']}\n  summary: {e['summary']}"
        if e.get("use_when"):
            line += "\n  use_when: " + "; ".join(e["use_when"][:5])
        if e.get("not_for"):
            line += "\n  not_for: " + "; ".join(e["not_for"][:3])
        lines.append(line)
    user = (
        "A user sent this request to a coding agent:\n<request>\n" + prompt[:MAX_PROMPT_CHARS] +
        "\n</request>\n\nCandidate skills:\n" + "\n".join(lines) +
        "\n\nWhich candidates genuinely fit the request (would clearly help do it)? Pick 0 to 3. "
        'Answer with only JSON: {"fit": ["<id>", ...]}'
    )
    body = json.dumps({
        "model": HAIKU_MODEL,
        "max_tokens": 150,
        "messages": [{"role": "user", "content": user}],
    }).encode()
    req = urllib.request.Request(HAIKU_URL, data=body, method="POST", headers={
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    })
    try:
        with urllib.request.urlopen(req, timeout=HAIKU_TIMEOUT) as resp:
            data = json.loads(resp.read())
        text = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")
        m = re.search(r"\{.*\}", text, re.S)
        fit = json.loads(m.group(0)).get("fit") if m else None
        if not isinstance(fit, list):
            return None
        valid = {e["id"] for _, _, e, _ in candidates}
        return [i for i in fit if isinstance(i, str) and i in valid][:MAX_SHOWN]
    except Exception:  # noqa: BLE001 - any network/parse error falls back
        return None


# ---------------------------------------------------------------- output

def eligible(e):
    # Older catalogs used "read" to bypass invisibility. Never follow those paths.
    if e["invoke_type"] == "slash":
        return bool(re.fullmatch(r"/[\w.-]+(?::[\w.-]+)?", e.get("slash") or e["invoke"]))
    if e["invoke_type"] != "skill" or e.get("visible", True) is not True:
        return False
    # Old generated rows incorrectly set visible=True. Only the bundled pack
    # can be rechecked locally without looking up other installs or settings.
    source = e.get("source", "")
    external = source in ("skillshare", "omc") or (source.startswith("plugin:") and source != "plugin:mega-pack")
    checked = e.get("model_invocable")
    return checked is True or (checked is None and not external)


def how_to(e):
    if not eligible(e):
        return "skip this unavailable skill"
    if e["invoke_type"] == "slash":
        return f"tell the user to run `{e.get('slash') or e['invoke']}`"
    inv = e["invoke"]
    # Locked TOML and cached indexes can predate the inventory fix. Check the
    # bundled descriptor, never a catalog-supplied path or a shared display name.
    if inv.startswith("mega-pack:") or e.get("id", "").startswith("mega-pack:") or e.get("source") == "plugin:mega-pack":
        match = re.fullmatch(r"mega-pack:([a-z0-9-]+)", inv)
        if not match or e.get("id", inv) != inv:
            return "skip this unavailable skill"
        path = os.path.join(HERE, "..", "..", "skills", match[1], "SKILL.md")
        try:
            with open(path, encoding="utf-8") as f:
                header = f.read(8192)
        except (OSError, UnicodeError):
            return "skip this unavailable skill"
        fm, _ = split_frontmatter(header)
        how = invocation(fm, inv) if fm else None
        if not how:
            return "skip this unavailable skill"
        if how["invoke_type"] == "slash":
            return f"tell the user to run `{how['slash']}`"
    return f"invoke the `{inv}` skill with the Skill tool"


def render(decision, candidates):
    if decision == "single":
        e = candidates[0][2]
        return (
            "skill-suggest: the skill below likely fits this request. If it does, "
            f"{how_to(e)}. If it clearly doesn't fit, ignore this note silently.\n"
            f"- {e['name']} ({e['id']}): {e['summary']}"
        )
    if len(candidates) == 1:
        e = candidates[0][2]
        return (
            "skill-suggest: the skill below may fit this request (weak match). Only if it "
            f"clearly fits, {how_to(e)}. Otherwise ignore this note silently.\n"
            f"- {e['name']} ({e['id']}): {e['summary']}"
        )
    lines = [
        "skill-suggest: several skills may fit. Before starting, ask the user which to use with the "
        "AskUserQuestion tool (one question, multiSelect true, one option per skill: label = name "
        "or id for duplicate names, description = summary; add an option 'None — just do it'). "
        "Follow only the How lines for the selected options. Only the user can run slash commands."
    ]
    for _, _, e, _ in candidates:
        lines.append(f"- {e['name']} ({e['id']}): {e['summary']}\n  How: {how_to(e)}.")
    return "\n".join(lines)


def hook_output(decision, candidates):
    labels = [c[2]["name"] for c in candidates]
    names = ", ".join(e["id"] if labels.count(e["name"]) > 1 else e["name"] for _, _, e, _ in candidates)
    return {
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": render(decision, candidates),
        },
        "systemMessage": f"💡 skill-suggest: {names}",
    }


def evaluate(index, prompt, use_haiku=False):
    """Full decision for a prompt. Returns dict(decision, candidates, ranked, haiku)."""
    cfg = config_from(index)
    ranked = rank(index, prompt, cfg["norm_k"])
    decision, cands = decide(ranked, cfg)
    haiku = None
    if decision == "choice":
        key = os.environ.get("ANTHROPIC_API_KEY", "").strip() if use_haiku else ""
        if key:
            fit = haiku_filter(prompt, cands, key)
            haiku = {"used": True, "ok": fit is not None, "fit": fit}
            if fit is not None:
                cands = [c for c in cands if c[2]["id"] in fit]
                if not cands:
                    decision = "none"
                elif len(cands) == 1:
                    decision = "single"
        cands = cands[:MAX_SHOWN]
        if decision == "choice" and len(cands) == 1:
            decision = "none"  # one weak match: too noisy to show unless Haiku confirmed it
    return {"decision": decision, "candidates": cands, "ranked": ranked, "haiku": haiku}


def log_decision(cdir, result):
    """Log only the decision metadata used by the local tuning report."""
    path = os.path.join(cdir, "log.jsonl")
    try:
        if os.path.getsize(path) > LOG_MAX_BYTES:
            os.replace(path, path + ".1")
    except OSError:
        pass
    shown = {c[2]["id"] for c in result["candidates"]}
    rec = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "decision": result["decision"],
        "candidates": [
            {"id": r[2]["id"], "score": round(r[0], 3), "shown": r[2]["id"] in shown}
            for r in result["ranked"][:5]
        ],
    }
    try:
        with open(path, "a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except OSError:
        pass


def main():
    try:
        data = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        return
    prompt = data.get("prompt") or ""
    if not isinstance(prompt, str):
        return
    cwd = data.get("cwd") or os.getcwd()
    if skip_reason(prompt, cwd):
        return
    cdir = bi.catalog_dir()
    index = load_index(cdir)
    if not index or not index.get("entries"):
        return
    result = evaluate(index, prompt, use_haiku=False)
    log_decision(cdir, result)
    if result["decision"] == "none" or not result["candidates"]:
        return
    sys.stdout.write(json.dumps(hook_output(result["decision"], result["candidates"]), ensure_ascii=False))
    sys.stdout.write("\n")


if __name__ == "__main__":
    try:
        main()
    except BaseException:  # noqa: BLE001 - a hook must never fail the prompt
        pass
    sys.exit(0)
