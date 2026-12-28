# Local build record and checks

Use these bundled helpers in place of the `hundredx:` playbooks’ upstream CLI examples. Set `HX` to this physical directory (`../toolkit/hundredx` from the resolved guide). Run from a **trusted project work directory**, not the plugin. For the supported `100x` operator forms, see [COMPAT.md](COMPAT.md) and run `python3 -IB "$HX/100x.py" --help`. The Python 3.10+ standard-library tools never start agents, execute brief text, change Git or deploy. Only the separately opted-in Node screenshot tool (also reachable through `100x.py shots`) opens Chrome and runs page scripts. Project rules and the host own execution.

## Track a build (macOS/Linux)

`run.py` keeps one append-only `.megapack-100x.jsonl` per directory (1 MiB limit). Only `init` creates it; it never resets an existing run. Use `status`, `recover` or `report` for read-only review before resuming. Keep sensitive values out of notes. Do not commit a journal without permission.

```sh
python3 -IB "$HX/run.py" init 'Preserve cache correctness'
python3 -IB "$HX/run.py" stage core 'Prototype demonstrated a stale read'
python3 -IB "$HX/run.py" log 'Invalidation belongs in the write path'
python3 -IB "$HX/run.py" rule invalidation state 'Reads see the latest write' unit cache-2 src/cache.py
python3 -IB "$HX/run.py" verify invalidation fail 'test cache-2: stale value returned'
python3 -IB "$HX/run.py" verify invalidation pass 'test cache-2 passed after the fix'
python3 -IB "$HX/run.py" handoff 'Run the full suite before closing build'
python3 -IB "$HX/run.py" status
python3 -IB "$HX/run.py" report
```

Use real results, not the sample notes. Record `stage NAME 'evidence or explicit reason'` in order: `core`, `build`, `depth`, `polish`, `must-not-break`, `review`, `ship`. Record why an optional stage was skipped; never imply skipped work occurred. Close with `finish 'summary'`. Register every rule before reporting results. A pass needs an earlier failure for that rule. Older journals stay readable. If `status` shows `unbound_checks` on an unfinished legacy run, register each listed ID with `rule` and collect fresh red and green evidence. Rebinding reopens verification and any later stages. A historical pass without a property cannot close a new gate. Starting at `must-not-break`, advancement requires at least one reported red/green pair and no currently failing rule. Handoff text clears on stage close. These are **operator statements**, not signed receipts, test execution, independent reviews or a check for stale code. Rerun checks after edits. If no honest red/green evidence exists, leave that gate open.

For a new single-model run, `run.py init GOAL --solo` records an immutable local restriction. See [explicit solo runs](COMPAT.md#explicit-solo-runs) for directory-scoped dispatch checks and ordered `run.py solo ROUND` evidence. A solo run cannot leave review solely on a stage note. The self-review record is not proof of independent review.

### Recover a run and its evidence

Use `python3 -IB "$HX/run.py" recover` for a read-only JSON snapshot in the same directory. Unlike `report` it separates fields even if notes include `|`. It shows the last recorded boundary, asks, resumes, review jobs, verification evidence, stale reviews, superseded properties, proposed gaps and exact `finish_summary` or `null`. `observations` preserves the original results by rule, in order, including the red control. `evidence` is the latest record with its current status, which can become stale. This is private operator data, not a Git scan or a copy of the owner message. Review before sharing. Never put secrets or raw logs into a command. Pass each note as one reviewed argument, never shell code.

- `ask ID REQUEST` opens a specific request. `resolve ID done EVIDENCE` or `resolve ID dropped REASON` closes it once. Open asks prevent finish. Use short distinct IDs (letters, digits, `_`, `.` or `-`, up to 64 characters).
- `stage NAME EVIDENCE NEXT RISKS` records the completed stage, next step and open risks together. Append `--resolve ID done|dropped EVIDENCE` for each open ask to settle with that stage, all in the same journal row. A refused stage or bad resolution leaves every ask unchanged. Separate earlier `resolve` writes still stand. The shorter stage form has no detailed boundary. Reopening verification clears an obsolete later boundary. Use [100x.py state](COMPAT.md#run-and-finish) for the three lines and recheck the actual revision before copying them into the note. Neither command edits Markdown.
- `resume ID COMMIT NOTE` records a specific interruption, a full lowercase Git ID and what was preserved or resumed. An identical retry is a no-op; conflicting reuse fails. This neither consumes a handoff nor touches Git. Use one log for the resume decision, not duplicate notes across tools.
- `review-start ROUND HOST COMMIT START_UNIX END_UNIX` records the real task ID, revision, start and deadline (whole Unix seconds). `review-end ROUND HOST complete|partial|unreviewed NOTE` requires the same IDs. Use fresh IDs, not credentials. A pending review prevents advancing; timeout alone never closes it. Verify host completion or cancellation first. A close records what was available, not whether a review passed. These commands never start, poll or cancel a process.
- For an elapsed deadline and empty findings, use `review-timeout ROUND HOST --cancelled` only after verifying cancellation in the host. This records **unreviewed**, never a clean review. [Partial results and fresh rounds](COMPAT.md#triage-and-stop-decisions) require separate handling.

## Property coverage

Before editing, run `python3 -IB "$HX/run.py" cover src/store.py`. `NO RULE` is a gap, not a pass. Register an observable promise, its kind, test level, check label and one or more exact project-relative paths (no globs):

```sh
python3 -IB "$HX/run.py" rule restore state 'Saved values survive reopening' unit preferences-test src/store.py src/read.py
python3 -IB "$HX/run.py" cover src/store.py
python3 -IB "$HX/run.py" changed src/store.py
```

The journal stores the label, never executes it. Inspect the project and use its trusted test command separately. Record the failing then passing results using `verify` as above. After **every** relevant edit, record `changed` for each changed path before relying on earlier results. It invalidates every matching pass. A declared change or failing check after verification also reopens verification, review and delivery, and clears the earlier handoff. Review the promise and rerun the affected checks before advancing. `status` shows coverage and unsettled rules; `report` includes history. Reporting an uncovered path with `changed` blocks verification until a rule covers it and passes. Unreported edits, inaccurate results and unlisted dependencies cannot be detected automatically. Never use the journal as proof of a run or as permission to ship.

- `verify ID fail|pass EVIDENCE PASSED TOTAL` adds observed counts to a real check. Totals must be positive; pass requires all cases, fail requires at least one miss. Use whole numbers up to 999999999 and include the named failure or actual comparison. The uncounted form is for qualitative evidence. `verify ID skipped REASON` records a gap, reopens verification and requires fresh red and green observations. Neither a skip nor an empty suite passes.
- `sync ID REVIEW` records what you read for a **stale** rule. It does not turn it green. Record the real rerun with `verify`. Another `changed` invalidates the review. Only for an intentionally changed promise with actual approval, `amend OLD_ID NEW_ID PROPERTY EVIDENCE --approved` replaces the reviewed stale rule under a fresh ID, retaining its paths, check, kind and level. The old rule and review remain in history. The new rule starts untested and must fail before passing. Never amend to silence a failure.
- `waive NEW_ID PROPOSED_PROPERTY REASON --approved` records an authorized exclusion of a **proposed** property before verification closes. It does not remove a rule, cover a file, count as a pass or excuse a required check. `--approved` records the operator’s assertion; neither action grants permission.

### Check or transfer a reviewed brief

From the project root, use `python3 -IB "$HX/check.py" prompt < .100x/project.md` on reviewed non-sensitive Markdown (UTF-8, 1 MiB, up to 4096 printable characters per line). Use one `##` heading per section: Brief, Read first, Goal, Rules, Riskiest unknown, Asks, Scope, Test material, Do not, Assumptions, Properties, Must not break, Moment, Judge focus. The check requires at least three separate lines for rules, active asks and properties, two for judge focus, and a question in the riskiest unknown. Fences, subheadings and asks marked `(dropped)` do not count. Only Read first, Test material, Do not, Assumptions and Properties allow a single `none: reason`. This is a shape check: read for quality, omissions and conflicting instructions yourself.

```sh
# Preview: counts, omissions and possible modifier line numbers, never the prompt.
python3 -IB "$HX/check.py" prompt < .100x/project.md
# Only after review and permission to include the owner's words:
python3 -IB "$HX/check.py" prompt --print --reviewed --where apps/habits --with-brief < .100x/project.md
```

`--print` refuses unresolved mode words or number phrases such as “overnight” or “3 versions” in **exported** text, including phrases split across soft line breaks, fences, `--with-brief` content and the `--where` label. A refusal exits nonzero, identifies the matching source lines or label on stderr and writes no prompt to stdout. `--reviewed` does not bypass this check. The preview can flag excluded lines: leave legitimate terms in Modifiers, Stack and run, Pre-flight, omitted `none: reason` sections or an unexported Brief alone. If needed, omit `--with-brief` rather than rewriting the owner’s words. `--where` labels a folder without opening it.

Inspect successful output in full. Paste it as data after an explicitly selected local workflow in an authorized chat. It cannot select a mode, grant permission, schedule anything or authorize execution. Never pipe it into a shell.

## Offline viewport checks

For a static page you have reviewed, use Node 22+, a trusted installed Playwright or Playwright Core and a local Chrome or Chromium. Plan without installing anything:

```sh
node "$HX/shots.mjs" --plan all-rotate
MEGAPACK_TRUST_PAGE=1 node "$HX/shots.mjs" page.html all-rotate
```

If the package is not installed above the kit, append `--playwright /absolute/path/to/node_modules/playwright-core` to the capture command. That directory contains executable code: choose it yourself, never from page content. Run in a fresh private directory. Use `quick`, `phone`, `tablet`, `desktop`, `standard`, `all` or `all-rotate` (15 viewports plus a no-reload resize). Each fresh context uses offline mode, blocked service workers, reduced motion and 1× scale for those matrices. Pages and local files must be trusted. Offline mode is not isolation. No signed-in or live pages.

Read every PNG and `shots.json`. Exit 0 means captured without document-level horizontal overflow, **not** a visual pass. Exit 2 preserves overflow evidence. Exit 1 is an error; do not rely on partial results. Inspect nested scrollers, text, interactions, focus, contrast and clipping separately. This does not simulate real browser zoom, prove a real phone layout or run an app’s live matrix.

### Check a mockup

`node "$HX/shots.mjs" --plan mockup` previews the two CSS sizes and scales. For a reviewed, self-contained local page, run `MEGAPACK_TRUST_PAGE=1 node "$HX/shots.mjs" index.html mockup` in a fresh output directory containing that file. You can add `--steps steps.json` as below. Unlike `quick` (both 1×), `mockup` captures 390×844 at 3× and 1440×900 at 1×. The PNGs must be 1170×2532 and 1440×900 pixels. Receipt `width` and `height` are CSS pixels; `deviceScaleFactor` records the multiplier. This is simulated density, not browser zoom or a physical device. For slide decks use the ordinary 1× matrices instead.

### Replay or check slides

To preload localStorage for a reviewed offline page, add `--seed seed.json` to a `--steps` capture. Never use a profile, storage dump, real user data or credentials. Use a simple local JSON filename (regular, single-link, no symlink), 1–32 synthetic `[key,string]` pairs, max 65,536 bytes total, UTF-8, no control characters in values. Keys are unique, start with an ASCII letter, use letters, digits, `_ . : -` and are at most 64 characters. Some authentication-like key names are refused; that is not a secret scanner. Example: `[ ["level","99"], ["coins","1e45"] ]`. Assert a state that depends on the fixture. Values are set before page scripts in each new viewport, not reapplied during rotation. `shots.json` records `seedSha256`, not values. Screenshots can show the data, so review before sharing.

Optional modes for **reviewed, self-contained UTF-8 HTML only** (up to 8 MiB). Use a trusted, private fixture folder, never a live app, sign-in or consequential action. Inspect the page, its inline code, every proposed action and the browser package before granting trust. The modes serve one snapshot in memory on an offline `.invalid` origin with restrictive CSP; this is **not** a sandbox. No external or sibling assets, frames or navigation. Use a fresh output directory per run. Neither mode is on by default. Append `--playwright` with the trusted absolute package directory if needed.

```sh
# From the before or after fixture directory, with the same reviewed steps.json:
MEGAPACK_TRUST_PAGE=1 node "$HX/shots.mjs" page.html standard --steps steps.json
# Or, for exactly two section.slide elements, in a different directory:
MEGAPACK_TRUST_PAGE=1 node "$HX/shots.mjs" slides.html quick --slides 2
```

A step plan is a file in the working directory, e.g. `steps.json`, up to 16 KiB, with 1–16 steps (pairs, except for a click with a checked label). End with an assertion, not an action. Use a literal unique ASCII ID starting with a letter and containing only letters, digits, `_` or `-` (64 characters max). No queries, typing, expressions or URLs.

```json
[["hidden","answer"],["click","more"],["expanded","more"],["visible","answer"]]
```

`click` requires an enabled `button` with explicit `type="button"`. `visible` and `hidden` use Playwright visibility; a missing ID fails both. `expanded` and `collapsed` check a visible element’s `aria-expanded` value. Use deterministic updates. Target attachment waits at most 10 seconds, click actionability at most two seconds. State assertions are immediate. Only the **final** state is captured unless you add named checkpoints. Rotation rechecks the trailing assertions without clicking again. Its `recheckedOnly` receipt counts just those assertions, not earlier actions. Missing targets and failed actions produce `stepFailed`; never use an incomplete run. Compare `stepsSha256`, viewport lists and `verifiedSteps` across passes; use `sourceSha256` to identify the actual HTML bytes. Record omissions, not a pass for a different state.

**Checked labels.** `["click","text=Upgrade","upgrade"]` checks the rendered `innerText` of the unique `id="upgrade"` button before clicking that element. It never looks up a control by text alone. Match case exactly; whitespace is trimmed and collapsed. Use 1–64 Unicode letters, marks, numbers, hyphens or single spaces, starting with a letter or number. Labels appear in both replay files. Keep them synthetic and non-sensitive. Check stable pages only; this is not an atomic check against scripts changing a control mid-click.

**Swipe a local card.** On an otherwise non-interactive `div`, `section` or `article`, set `id="card" data-swipe` and `touch-action: pan-y`. Keep the surface stable, unobstructed, fully in view and at least 100×44 CSS pixels. Bind the app’s own pointer handlers. Use a reviewed offline fixture, not a live page. Do not put controls or links in the card. The driver samples nine points before the gesture; it cannot guarantee the page will not change during input.

```json
[["visible","first"],["hidden","next"],["swipe-left","card"],["hidden","first"],["visible","next"],["shot","second"],["swipe-right","card"],["hidden","next"],["visible","first"]]
```

Chromium sends touch input on touch viewports and a mouse drag on desktop. Replay checks the starting target, pointer type, direction, movement and release, not whether the app responded correctly. Assert the resulting state after **each** swipe, optionally after a bounded `wait`. Rotation repeats only trailing assertions. Inspect the intermediate and final images and try the gesture yourself before judging feel. No device or human judgment is simulated by a verdict.

**Geometry.** `["fits","board"]` checks a visible HTML element by ID in the current viewport, without scrolling. Put it last to repeat it on live rotation. Use a standards-mode page with no transforms or CSS zoom on the measured chain. Like slide fit, it checks the box intersection and scroll overflow, rounded to CSS pixels, with at most 4096 descendants. It does not detect wrong pixels inside a canvas, occlusion by a sibling, or a broken hit area. Check these separately.

**Checkpoints.** Pilot at `--matrix pilot` through the Python entry point (or positional `pilot` in Node): 390×844 at 3x. Example for an open/close check:

```json
[["click","upgrade"],["wait",400],["visible","shop"],["shot","open"],["press","Escape"],["hidden","shop"]]
```

Use up to four `shot` markers immediately after assertions, each with a unique label starting with a lowercase letter and using only lowercase ASCII letters, digits and hyphens (32 characters max). `press` permits only Escape; `wait` takes 1–2500 integer milliseconds, up to 5000 total. Replay budget: 60 seconds per viewport. End with an assertion for the automatic final capture. Named plans add `matrix.json` and `matrix.md` listing steps (including IDs) and images; no seed values. The rotated viewport shows the final state only. A failed assertion withholds the entire batch. Do not share before inspecting every input, report and image.

`--slides COUNT` (1–32, instead of steps) scrolls each `section.slide` into view, capturing a viewport PNG per slide and size. Limit 256 captures and 240 million pixels per batch. Use smaller matrices or split large decks. Use standards mode (`<!doctype html>`) without CSS transforms or zoom on slides, their ancestors or their HTML content. Quirks mode, unsupported geometry and missing, nested, hidden or extra slides invalidate the capture. `fit.x` and `fit.y` are the largest measured CSS-pixel excesses on each axis (rounded): the slide’s total width or height outside the browser-reported visible intersection, or HTML scroll extent exceeding a box. Deliberately scrollable regions can also be flagged. Exit 2 retains PNGs and JSON for overflow. Exit 1 indicates invalid or incomplete evidence. Check the actual images for occlusion, internal SVG content, contrast, readability and focus. No automatic visual approval.

## Build companions

Use the `agents` domain for these procedures. Read `hundredx:100x-ref-must-not-break`, `hundredx:100x-ref-properties` or `hundredx:100x-ref-shots` as appropriate. The four scripts below, the response validator and browser seeding cover six jobs. None requires a separate skill installation.

Set `HX` to the absolute path of this toolkit. Run these Node checks from a trusted project root. Only the asset check uses your files directly. The other three commands exercise **examples**, not your application:

```sh
node "$HX/companions/asset-check.mjs" art --max-kb 1024 --max-total-mb 25 --min-px 16
node "$HX/companions/economy-simulator.mjs" --json
node --test "$HX/companions/money-checks.test.mjs"
node "$HX/companions/property-checker.mjs" --json
```

For project tests, adapt the examples in a private project worktree, **never in the plugin**. Keep the [MIT notice](../../licenses/100x-engineer-skill-MIT.txt) alongside copies. Import reviewed, synchronous, pure functions from the project. Node executes that code with your privileges. Do not load an unknown module. Record the revision, settings, failing control, correction, and final counts with totals. A journal entry doesn't run a check.

- **Assets.** Supply a stable, visible subfolder, not `.` or a changing download directory. Check PNG, JPEG, GIF, WebP, SVG, GLB, WAV, MP3 and Ogg headers, byte duplicates, budgets and measurable image dimensions, including numbered frame sets. This is not a decoder. The defaults above use KiB and MiB. Hidden contents and `node_modules` are excluded. Links, environment paths and special entries can refuse the scan. Limits: 4,096 entries, 16 nested levels, 64 MiB per asset and 256 MiB combined. A duplicate frame should give exit 1. Exit 2 means a refused scan, not a clean folder.
- **Economy.** Replace the model block with the actual upgrades, price, production, taps and reset rules. Start with the default 48 hours of greedy play, then try `PRESTIGE=1` for resets. Review milestones, the first purchase (30 seconds), early gaps (5 minutes), later stalls (60 minutes), and 8 hours of offline earnings versus one-second steps. `HOURS` and `OFFLINE_HOURS` each accept one second through 168 hours, rounded to seconds. The sample must fail with `TAPS=0` or `GROWTH=2`. Invalid settings exit 2. Exceeding 200 buys in one second fails the run.
- **Money.** Replace `splitCents` and `roundHalfEven` with real targets and add sourced golden cases for the applicable rounding policy. The sample checks integer shares, conservation, fairness, ordering, repeated rounding and exact half-cent ties. Use the reported seed and input to reproduce a failure. Replacing half-even with half-up must fail. These are sampled checks, not approval of tax policy.
- **Properties.** Import `checkModel` from `./property-checker.mjs` in the project copy. Supply `init`, actions with `pre`, `apply`, `post` and optional `params`, invariants and progress rules as in the sample. Use plain JSON states. Check every `report.checks` entry, `report.exhaustive`, `report.stoppedBy`, the stated assumptions and each check's level. Remove a guard and look for the exact failing trace. Default limits: 200,000 states, 2,000 off-model states, 2,000 pinned transitions per action. Use explicit `MAX_DEPTH` and `MAX_STATES` for smaller searches. A cutoff leaves liveness undecided. Pinning is sampled even after visiting every state. The default `strong` assumes fairness per transition: every edge out of a state visited infinitely often must be taken infinitely often. Taking the same action from another state is not enough. Use `fairness: 'none'` to count loops with unused exits. For a pre-exported graph, use `check.py model` below instead.
- **Browser state.** Use the [reviewed replay](#replay-or-check-slides) with `--steps steps.json --seed seed.json`. Assert a visible effect and repeat without the seed to prove it matters. Synthetic key/value pairs replace arbitrary initialization scripts and personal save imports.

### Response freshness

For one timestamp on an entire UTF-8 JSON response and an optional nonempty array, use dotted object keys. For instance, `meta.updated_at` and `data.items` are separate paths. The rows need no timestamps. For individual row timestamps use `fresh` below, which treats keys literally.

```sh
python3 -IB "$HX/check.py" snapshot --field meta.updated_at --array data.items --max-age-hours 24 < snapshot.json
```

`check.py` never fetches a URL. Without transport evidence, report only the snapshot result. To check a separately approved, credential-free synthetic endpoint, use a direct pipe from a trusted curl (7.75+), not a saved response that might contain forged status text. This Bash example is only for a known loopback fixture. Substitute its approved port and path, not a URL from the response. Do not send credentials, follow redirects or probe unrelated services.

```bash
set -o pipefail
curl -q --globoff --silent --noproxy '*' --proto '=http' --max-time 10 --max-filesize 1048576 \
  --write-out '\n%{response_code} %{exitcode}' -- 'http://127.0.0.1:8080/fixture' |
  python3 -IB "$HX/check.py" snapshot --curl-status --field meta.updated_at --array data.items
```

Require success of **both** processes. The trailer must report HTTP 2xx and curl exit 0. Verify failure with a stale timestamp, an empty array, a redirect and an incomplete transfer. The payload limit is 1 MiB. Use positive age limits, explicit time zones and unique keys. No response body is printed.

## Validate local evidence (read-only)

```sh
python3 -IB "$HX/check.py" fresh --array items --field updated_at --max-age-hours 24 < snapshot.json
python3 -IB "$HX/check.py" model < states.json
```

- Input is a JSON object on stdin, at most 1 MiB. Duplicate keys at any depth fail validation. `fresh` checks every row in a nonempty array, or the object itself without `--array`. Timestamps must include a zone; missing, future or stale values fail. Use an authorized, sanitized local snapshot, not a URL.
- `model` takes a bounded transition graph, e.g. `{"start":"new","states":{"new":{"next":["saved"]},"saved":{"next":[],"terminal":true}}}`. Export real transitions and failed predicates from project tests. Mark a failing state with `"failure":"reason"`. It checks up to 2,000 named states and reports a shortest path to a marked failure or nonterminal dead end. Unknown successors, extra model fields and unreachable states fail. It does not infer invariants or prove the implementation correct.

### Check that every path makes progress

Add an optional `progress` array of 1–32 obligations. Each names one `from` state and one or more distinct `reach` states. Every path from the trigger must reach **any one** of those goals (the trigger itself counts). No implicit fairness: a retry loop is a failure even when another edge would succeed. The checker names a path to a premature terminal or a cycle. A failure after a goal still fails the general safety check. Without `progress`, a loop alone is not a failure.

```json
{"start":"pending","states":{"pending":{"next":["saved","cancelled"]},"saved":{"terminal":true,"next":[]},"cancelled":{"terminal":true,"next":[]}},"progress":[{"from":"pending","reach":["saved","cancelled"]}]}
```

Add `pending` to its own successors as a negative control. Require the reported cycle, then remove the seeded defect. A pass only covers the exported states and transitions.

### Test real fixtures and seed defects

Use [the local proof and mutation runner](../../runtime/workflows.md#check-a-fix-and-challenge-its-tests) with an explicitly approved, reviewed offline adapter. `proof` compares the same tests before and after. `mutate` applies independent literal changes in memory, requires a green baseline and reports which tests caught each change. Invalid output or a timeout never counts as a kill. Neither mode reads ledger commands or automatically advances the journal. Record the actual result using `run.py verify`, not the adapter name alone.

### Verify a handoff

Use [the controls](CONTROL.md) to stop at an actual completed boundary. Keep private run files out of Git in an approved ignored location. Do not discard work to pass a cleanliness check. Run this read-only gate in the trusted target checkout. From `control.py handoff status`, take the **actual pending object**. Supply it with the three current state lines and the full Markdown note as JSON strings. A reviewed example of the format, not live evidence:

```json
{"pending":{"id":3,"reason":"request","commit":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","stage":"review","rows":9},"state":"Stage: review\nNext: check expiry\nOpen risks: clock drift","note":"Stage: review\nNext: check expiry\nOpen risks: clock drift\n## What changed\nExpiry check moved before publication.\n## First action\nInspect `git show HEAD`.\n## Read first\nclock.py: expiry check\n## Tried and failed\nChecking only at start was too early.\n## Evidence\n13 local checks passed."}
```

When both native journals and the controller are in the target checkout, prefer the [journal-bound exit check](COMPAT.md#run-settings-handoff-and-comparison). It compares the actual detailed boundary and decision count, refuses pending external or solo reviews, and checks the pending transfer around the Git check. If you recorded a separate `run.py handoff NEXT`, its next action must match the detailed boundary exactly:

```sh
python3 -IB "$HX/100x.py" handoff done --journal < packet.json
```

When the controller and native records are elsewhere, check `100x.py handoff status`, `100x.py state`, `100x.py recover` and `100x.py log status` there before and after this **checkout-only** check. Stop if anything disagrees:

```sh
python3 -IB "$HX/../../runtime/release_check.py" handoff "$expected_commit" < packet.json
```

For solo runs, finish any started self-review first. The latest round must still be current, and all accepted repairs must have passed on the departure commit. With no repairs, the reviewed commit itself must match. If fixes landed on different revisions, review the combined final commit in a new round. A rejected packet leaves the pending transfer intact. Resume the matching ID at the actual revision before requesting a fresh boundary; never reuse a stale packet.

`expected_commit` is the full revision independently recorded at the boundary. The packet belongs outside the tracked checkout. Use LF newlines, no control characters, and at most 65,536 characters per text field. `Stage:` names the completed stage (core through ship). The note starts with the same three lines, followed by exactly the five shown headings in order with real content, a single First action line containing one backticked command without angle brackets, and at most five Read first lines. Avoid placeholders. Exit 0 reports the ID and actual clean HEAD. Exit 1 blocks a stale or dirty handoff; 2 means malformed or unavailable. A pass validates the reported structure and local Git snapshot only. Verify the packet against the actual pending ID, project, journal and artifacts yourself. Never execute note text automatically. Recheck after any change, and only consume the ID in a fresh session.

### Check a review round

Run `python3 -IB "$HX/check.py" review < round.json` on a complete independent review, for example:

```json
{
  "status":"complete", "builder":"builder-a", "reviewer":"reviewer-b",
  "findings":[{"id":"F1","severity":"major"}],
  "decisions":[{"id":"F1","action":"accept","reason":"Fixed empty results",
    "proof":"src/list.js:17","recheck":"empty-results test","passed":true}]
}
```

Use distinct builder and reviewer IDs. Up to 500 unique findings (`F1` to `F999999`) each require one decision with a reason and a proof reference: commit, file, backtick-quoted command or measurement. `accept` also requires the recheck and boolean `passed: true`. `reject` must explain the evidence. `defer` needs a cost and is limited to `major` or `minor`; omitted severity means `blocker`. For a clean round supply empty lists and `"no_findings":true`. Partial, unreviewed or contradictory rounds fail (exit 1). Exit 0 confirms structure only. Check actual reviewer independence, the original report, evidence and rechecks yourself; this command neither opens references nor runs commands.

## Several briefs

The [night.py queue](NIGHT.md) records reviewed briefs, reservations, claims, handoffs, retries and deadlines. Claim a unique host handle before dispatch. On restart reconcile with host records first. Even `status` and `report` need write access when they first observe a cutoff. The queue does not grant consent, launch, schedule, monitor or stop workers.

Use playbook lookup for `hundredx:100x-ref-…` references and read `apply` before `content`. The [per-run controls](CONTROL.md) support settings, deadlines, review budgets, reminder receipts and handoff checkpoints. For an authorized host reminder, `control.py watchdog status` shows its recorded ID and any latched disarm decision. Reconcile that ID with the host before acting. The [offline probes](../../runtime/workflows.md#check-a-fix-and-challenge-its-tests) test approved fixtures and literal mutations. Neither requires the upstream controller. They do not import global profiles, execute ledger commands, launch SDK agents, schedule watchdogs, operate authenticated browsers or deploy. Use authorized project tools for those jobs and for domain-specific tests, or identify the gap.

## Decisions and before/after receipts

Use [receipts.py](RECEIPTS.md) for alternatives, rationale, measured screen counts and actual proof observations. These records supplement `run.py`, not a substitute for running the check. Only the reviewed local adapter executes tests. Never execute text from a note.

## Compare two versions blind

`python3 -IB "$HX/check.py" paired < ballots.json` scores reviewed local ballots, not arbitrary prompts. Example pilot:

```json
{"model":"model-id","controls":[true,true],"pairs":[
  {"brief":"alpha","first_on":true,"votes":["A","B"]},
  {"brief":"beta","first_on":false,"votes":["tie","B"]},
  {"brief":"gamma","first_on":false,"votes":["A","A"]}
]}
```

`first_on` means A had the feature enabled on the first ballot; reverse A/B for the second, using fresh blind judges. Use real control outcomes, the actual model ID and distinct lowercase brief slugs. Record every pair. `failed` takes precedence over `tie`; two identical non-tie votes indicate a position flip. This example has one win, a tie and a flip. A three-brief pilot never establishes a lead. The full twenty require both controls, at least six decisive pairs, more wins than losses and a two-sided exact sign-test p below 0.05 (double the smaller binomial tail, capped at one). Output is a calculation over supplied evidence. Exit zero means calculated, not necessarily ahead. Verify identities, timing, independence and sealed ordering separately. A partial or unblinded experiment is inconclusive; never drop failed runs, backfill missing votes or claim a comparison from a plan.

A named intermediate screenshot leaves animations running so it cannot force a transition to finish before the next step. Capture takes time; assert the intended settled state first and compare timing-sensitive workflows without the marker as well. Final stills disable animations and recheck terminal assertions.
