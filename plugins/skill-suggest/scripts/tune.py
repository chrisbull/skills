#!/usr/bin/env python3
"""Tuning report for skill-suggest.

  python3 -I tune.py                      report from log.jsonl (last 30 days)
  python3 -I tune.py --days 7             report window
  python3 -I tune.py --test "prompt" ...  rank one or more prompts (no logging)
  python3 -I tune.py --test "..." --haiku also run the Haiku filter on a choice

The report shows (a) the most suggested skills, (b) catalog skills never
suggested in the window, (c) 'choice' prompts whose top scores nearly tied, and
the current thresholds. Fix a bad match by editing the entry's triggers,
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
                        recs.append(rec)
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
    print(f"skill-suggest report  catalog={cdir}  entries={index['n']}  window={days}d  logged prompts={len(recs)}")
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
    print(f"\n(c) 'choice' prompts with near-tie top scores (gap < {tie}): {len(ties)}")
    for r in ties[-top:]:
        print(f"    {r.get('ts', '')[:16]}  \"{short(r.get('prompt', ''), 70)}\"")
        print("        " + "   ".join(f"{c['score']:.2f} {c['id']}" for c in r["candidates"][:4]))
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


def main(argv):
    p = argparse.ArgumentParser(description="Tune skill-suggest: usage report or prompt tests.")
    p.add_argument("--catalog-dir", help="default $SKILL_CATALOG_DIR or ~/.config/skill-catalog")
    p.add_argument("--test", nargs="+", metavar="PROMPT", help="rank these prompts and show the decision (no logging)")
    p.add_argument("--haiku", action="store_true", help="with --test: run the Haiku filter on a choice (needs ANTHROPIC_API_KEY)")
    p.add_argument("--days", type=int, default=30, help="report window in days (default 30)")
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
    report(cdir, index, args.days, args.tie, args.top)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
