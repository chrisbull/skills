#!/usr/bin/env python3
"""Tuning report for skill-suggest.

  python3 -I tune.py                      report from log.jsonl (last 30 days)
  python3 -I tune.py --days 7             report window
  python3 -I tune.py --test "prompt" ...  rank one or more prompts (no logging)
  python3 -I tune.py --test "..." --haiku also run the Haiku filter on a choice
  python3 -I tune.py --history            replay every prompt you typed in past sessions
  python3 -I tune.py --history --days 14 --show all   (all = include prompts with no match)

The report shows (a) the most suggested skills, (b) catalog skills never
suggested in the window, (c) dates and candidate IDs for near ties, and the
current thresholds. Fix a bad match by editing the entry's triggers,
examples or not_for in catalog/*.toml (set locked = true so the generator keeps
your edit), or move the thresholds in config.toml [suggest].
"""
import argparse
import json
import os
import sys
sys.dont_write_bytecode = True
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import build_index as bi  # noqa: E402
import suggest as sg  # noqa: E402


def short(text, n):
    text = " ".join(str(text).split())
    return text if len(text) <= n else text[: n - 1] + "…"


def parse_ts(ts):
    try:
        return time.mktime(time.strptime(ts[:19], "%Y-%m-%dT%H:%M:%S"))
    except (TypeError, ValueError):
        return None


def read_log(cdir, days):
    path = os.path.join(cdir, "log.jsonl")
    cutoff = time.time() - days * 86400
    recs = []
    for p in (path + ".1", path):
        try:
            with open(p) as f:
                for line in f:
                    try:
                        rec = json.loads(line)
                    except ValueError:
                        continue
                    t = parse_ts(rec.get("ts"))
                    if t is not None and t >= cutoff:
                        # Ignore legacy prompt excerpts and working paths without rewriting the logs.
                        recs.append({k: rec[k] for k in ("ts", "decision", "candidates") if k in rec})
        except OSError:
            continue
    return recs


def print_thresholds(cfg):
    print(f"thresholds: low={cfg['low']}  high={cfg['high']}  ratio={cfg['ratio']}  "
          f"max_candidates={cfg['max_candidates']}  norm_k={cfg['norm_k']}  (config.toml [suggest])")


def report(cdir, index, days, tie, top):
    cfg = sg.config_from(index)
    recs = read_log(cdir, days)
    names = {e["id"]: e["name"] for e in index["entries"]}
    print(f"skill-suggest report  entries={index['n']}  window={days}d  logged decisions={len(recs)}")
    print_thresholds(cfg)
    if index.get("warnings"):
        print(f"index warnings: {len(index['warnings'])} (run build_index.py to see them)")

    decisions = Counter(r.get("decision") for r in recs)
    print("\ndecisions: " + ", ".join(f"{k}={v}" for k, v in decisions.most_common()) if recs else "\ndecisions: none logged yet")

    single, choice = Counter(), Counter()
    for r in recs:
        shown = [c["id"] for c in r.get("candidates", []) if c.get("shown")]
        bucket = single if r.get("decision") == "single" else choice
        if r.get("decision") in ("single", "choice"):
            bucket.update(shown)
    total = single + choice
    print(f"\n(a) most suggested skills (top {top})")
    if not total:
        print("    none yet")
    else:
        print(f"    {'times':>5}  {'single':>6}  {'choice':>6}  skill")
        for sid, n in total.most_common(top):
            print(f"    {n:>5}  {single[sid]:>6}  {choice[sid]:>6}  {names.get(sid, sid)}  [{sid}]")

    never = sorted(sid for sid in names if sid not in total)
    print(f"\n(b) catalog skills never suggested in {days} days: {len(never)} of {len(names)}")
    for sid in never[: top * 2]:
        print(f"    {names[sid]}  [{sid}]")
    if len(never) > top * 2:
        print(f"    … and {len(never) - top * 2} more")

    ties = []
    for r in recs:
        c = r.get("candidates", [])
        if r.get("decision") == "choice" and len(c) >= 2 and c[0]["score"] - c[1]["score"] < tie:
            ties.append(r)
    print(f"\n(c) choices with near-tie top scores (gap < {tie}): {len(ties)}")
    for r in ties[-top:]:
        scores = "   ".join(f"{c['id']} ({c['score']:.2f})" for c in r["candidates"][:4])
        print(f"    {r['ts'][:10]}  {scores}")
    print("\nTry a prompt with: tune.py --test \"<prompt>\"")


def test_prompt(index, prompt, use_haiku):
    cfg = sg.config_from(index)
    print(f"\nprompt: \"{short(prompt, 100)}\"")
    reason = sg.skip_reason(prompt, os.getcwd())
    if reason:
        print(f"  decision: skip ({reason}) - the hook prints nothing")
        return
    result = sg.evaluate(index, prompt, use_haiku=use_haiku)
    ranked = result["ranked"]
    if not ranked:
        print("  no catalog entry matched any word")
    else:
        print(f"  {'#':>2}  {'score':>5}  {'raw':>6}  {'':1} skill / matched terms")
        shown = {c[2]["id"] for c in result["candidates"]}
        for i, (norm, raw, e, matched) in enumerate(ranked[:8], 1):
            mark = "*" if e["id"] in shown else ("." if norm >= cfg["low"] else " ")
            terms = ", ".join(sorted(matched, key=lambda t: -e["w"][t])[:6])
            print(f"  {i:>2}  {norm:5.2f}  {raw:6.2f}  {mark} {e['name']}  [{e['id']}]")
            print(f"  {'':>2}  {'':>5}  {'':>6}    {terms}")
    top = [round(r[0], 2) for r in ranked[:2]]
    print(f"  decision: {result['decision']}"
          + (f"  ({', '.join(c[2]['id'] for c in result['candidates'])})" if result["candidates"] else "")
          + f"   top scores {top}")
    if result["haiku"]:
        print(f"  haiku: {result['haiku']}")
    print("  legend: * shown to Claude, . above low but cut")


def history_prompts(days=None):
    """Prompts the user typed, from ~/.claude/projects/**/*.jsonl (deduped, oldest first).

    Skips subagent transcripts, meta/sidechain entries, tool results and
    harness tags, so only real user turns are kept.
    """
    import glob
    import re
    cutoff = time.time() - days * 86400 if days else None
    seen, out = set(), []
    root = os.path.expanduser("~/.claude/projects")
    for f in glob.glob(os.path.join(root, "**", "*.jsonl"), recursive=True):
        if "/subagents/" in f or (cutoff and os.path.getmtime(f) < cutoff):
            continue
        try:
            fh = open(f, errors="ignore")
        except OSError:
            continue
        with fh:
            for line in fh:
                if '"type":"user"' not in line and '"type": "user"' not in line:
                    continue
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                if d.get("type") != "user" or d.get("isSidechain") or d.get("isMeta"):
                    continue
                c = (d.get("message") or {}).get("content")
                if isinstance(c, list):
                    c = " ".join(x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text")
                if not isinstance(c, str):
                    continue
                c = re.sub(r"\s+", " ", c).strip()
                if not c or c.startswith("<") or c in seen:
                    continue
                seen.add(c)
                out.append((d.get("timestamp", ""), c))
    out.sort()
    return [c for _, c in out]


def history(index, days, show, top):
    prompts = history_prompts(days)
    counts, rows, skills = Counter(), [], Counter()
    for pr in prompts:
        why = sg.skip_reason(pr, None)
        if why:
            counts["skip: " + why] += 1
            continue
        ev = sg.evaluate(index, pr, use_haiku=False)
        d = ev["decision"]
        counts[d] += 1
        for c in ev["candidates"]:
            skills[c[2]["id"]] += 1
        if d != "none" or show == "all":
            rows.append((d, pr, ev["candidates"] or ev["ranked"][:2]))
    scope = f"last {days} days" if days else "all sessions"
    scored = sum(v for k, v in counts.items() if not k.startswith("skip"))
    hits = counts["single"] + counts["choice"]
    print(f"history: {len(prompts)} unique prompts ({scope}); scored {scored}; "
          f"suggested on {hits} ({(100 * hits // scored) if scored else 0}%)")
    print("  " + "  ".join(f"{k}={v}" for k, v in sorted(counts.items())))
    print_thresholds(sg.config_from(index))
    print(f"\nmost suggested skills:")
    for sid, n in skills.most_common(top):
        print(f"  {n:4d}  {sid}")
    print(f"\nprompts ({'all' if show == 'all' else 'with a suggestion'}):  S=single  C=choice  -=none")
    mark = {"single": "S", "choice": "C", "none": "-"}
    for d, pr, cands in rows:
        names = ", ".join(f"{c[2]['id']} {c[0]:.2f}" for c in cands)
        print(f"  {mark.get(d, '?')} {pr[:90]}")
        print(f"      -> {names}")
    print("\nFix a bad match: edit that entry's triggers/examples/not_for (locked = true), "
          "or set suggest = false to never suggest it.")


def main(argv):
    p = argparse.ArgumentParser(description="Tune skill-suggest: usage report or prompt tests.")
    p.add_argument("--catalog-dir", help="default $SKILL_CATALOG_DIR or ~/.config/skill-catalog")
    p.add_argument("--test", nargs="+", metavar="PROMPT", help="rank these prompts and show the decision (no logging)")
    p.add_argument("--haiku", action="store_true", help="with --test: run the Haiku filter on a choice (needs ANTHROPIC_API_KEY)")
    p.add_argument("--history", action="store_true", help="replay the prompts you typed in past sessions (no logging)")
    p.add_argument("--show", choices=["hits", "all"], default="hits", help="with --history: list only prompts with a suggestion (default) or all")
    p.add_argument("--days", type=int, default=None, help="report window in days (default 30; --history default: all sessions)")
    p.add_argument("--tie", type=float, default=0.05, help="near-tie gap for (c) (default 0.05)")
    p.add_argument("--top", type=int, default=15, help="rows per section (default 15)")
    args = p.parse_args(argv)

    cdir = bi.catalog_dir(args.catalog_dir)
    index = sg.load_index(cdir)
    if not index:
        print(f"no catalog at {cdir}", file=sys.stderr)
        return 1
    if args.test:
        print(f"catalog={cdir}  entries={index['n']}")
        print_thresholds(sg.config_from(index))
        for prompt in args.test:
            test_prompt(index, prompt, args.haiku)
        return 0
    if args.history:
        history(index, args.days, args.show, args.top)
        return 0
    report(cdir, index, args.days or 30, args.tie, args.top)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
