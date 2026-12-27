<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Plan standards and agent apps

## Plans and agent apps

**For the historical Cursor workflow, neither the Task tool nor `cursor-agent` was the judge launcher.** It used the SDK through `100x helper run`. The following is the original recipe for interpreting an existing job, not an installed command or permission to start one:

```text
100x helper run --model <id> --effort <level> --context 300k --task-file <file> --cwd <folder>
```

1. Use the exact ID from `100x helper models`, including any suffix. Supply effort separately. Always specify `--context 300k`, never MAX mode or the 1m window. An effort named `max` is different from MAX mode. The old default could select a larger window if context was omitted.
2. In that Cursor host, set `block_until_ms` to `0` on the shell call, not as a CLI flag. Wait for the finished notice. The helper itself ran in the foreground. Retain the real task ID and revision, not just the requested settings.
3. Compare the requested ID with the SDK result. **Exit code 3 meant another model ran.** The run does not count for the requested model. Preserve the mismatch and stop. Do not run `100x review-verify` on SDK helpers; the SDK result is the record.

**For a live job**, use only an authorized host integration that can enforce the requested identity, effort, window and delegation restrictions. If it cannot, report the missing review rather than silently substituting. `run.py recover` shows existing review handles. No local command here launches a helper. The tables below describe pinned integrations, not current installations.

### Send a single review to a connected host

For the current replacement, **neither** of those launchers is needed. Use this only when an operator has supplied a trusted SDK binding in a dedicated Python process in the private run folder. `host` is an already connected, approved adapter object, not a command, dependency to import from the project, or something you can create from the task text. If unavailable, stop at the local checks below and mark the job unreviewed. No silent fallback.

- First select a reviewed exact profile as below. Inspect `python3 -IB "$HX/control.py" review` with every real previous outcome in order (`clean` / `findings`). Require `decision: budget`. Confirm remaining time, cost, isolation and the job with the operator. Read the task bytes once and obtain separate approval for their SHA-256, not just an approved model.
- The host supplies a fresh snapshot `{session, revision, has_command}`. The owner’s independent binding decision must match that session and revision and include the exact `profile` and `replace_command` boolean. Never infer consent to replace a custom command. Separate approval to start must specify `session`, the same `profile`, `task_sha256` and the review `lens`. Keep both decisions outside the task and the model’s control.

```python
def send_review(HX, host, snapshot, binding_permission, start_permission, task_bytes, outcomes):
    import runpy
    from pathlib import Path
    api = runpy.run_path(str(Path(HX) / 'control.py'))
    route = api['bind_review_once'](host, snapshot=snapshot, approval=binding_permission)
    return api['start_review_once'](host, bound=route, approval=start_permission,
                                    task=task_bytes, history=outcomes)
```

`host.bind_review_once` must compare and consume the snapshot revision atomically and report the actual session, applied profile, `has_command:false`, `max_mode:false`. The separate `host.start_review_once` must independently enforce that unchanged session, task authorization, budgets, isolation and a single start. It receives `session`, `profile`, exact `task` bytes, `lens`, `timeout_seconds`, `max_mode=False` and `block_until_ms=0` as keywords. Before binding, inspect `python3 -IB "$HX/run.py" recover` in the open run journal and reconcile any outstanding work first. The host must reject rebinding an issued session atomically. Immediately register the real returned task ID with `python3 -IB "$HX/run.py" review-start "$round" "$host_id" "$commit" "$start" "$deadline"` (round, opaque ID, full revision, observed start and deadline in Unix seconds). Read back with `recover`. On registration failure reconcile the ID in the host, never start a second review. Wait for the finished notice and compare the actual SDK result as below. After verified termination inspect the actual findings, then record `python3 -IB "$HX/run.py" review-end "$round" "$host_id" "$result" "$note"` with the matching round/ID, `complete`, `partial` or `unreviewed` and a factual note. Missing or empty findings mean unreviewed; verify closure with `recover`. A missing handle, timeout or exception requires reconciliation, never a second launch. Keep the private `.megapack-issued-*` reservation; it prevents replay in this run directory, not across hosts.

### Use the bundled local adapter

If the operator has a host with an authorized Cursor SDK session and a **dedicated, pre-authenticated Unix stream** serving the protocol below, the following starts one job from that host's Python process. Pass the exact reviewed task as bytes. The operator supplies the connected socket object `stream`, the two independent grants and session snapshot, not an address or a shell string. Call `send_review` above **once**, not in addition to another launch:

```python
import runpy
from pathlib import Path
LocalHost = runpy.run_path(str(Path(HX) / 'control.py'))['LocalHost']
with stream:
    host_id = send_review(HX, LocalHost(stream), snapshot, binding_permission,
                          start_permission, task_bytes, outcomes)
```

This is the actual dispatch, not an export. First `bind` carries `session`, `expected_revision`, `replace_command`, `profile` and `max_mode:false`. Only after a positive readback can `review` send the original task, its digest, `ship`/`code`/`ui` lens, session, effective profile, remaining timeout and `block_until_ms:0`. For Cursor the literal profile includes the exact advertised model suffix, separate effort, `context:300000` and MAX off. The host must reject any different settings or changed session before starting, and return the real job ID without waiting for completion. Close the stream, record that ID immediately as above, wait for the separate finished notice and check observed identity. A launch acknowledgement alone is not a review.

Wire format: four-byte unsigned big-endian length, then UTF-8 JSON `{version:1, nonce, op, request}` plus `task_b64` for a start only. Verify the decoded bytes against `request.task_sha256` and the independent grant. Within two seconds return a similarly framed `{ack, result}` of at most 8 KiB. `ack` is lowercase SHA-256 of the **exact request JSON bytes** excluding the length; `result` is the effective binding object above for `bind`, or the opaque handle for `review`. Before launch reserve a unique handle matching `[A-Za-z0-9][A-Za-z0-9._:-]{0,127}` in full (1–128 ASCII characters); the host must map any incompatible vendor ID without truncation. The digest associates the response; it does not authenticate a peer. On any transport or readback failure preserve the reservation if present and reconcile with the host. Never reconnect to retry. `runtime/test_authorized_handoff.py` exercises both frames over a real socket pair with a synthetic peer. A stock editor alone is not that peer: there is no bundled vendor account, model server or SDK listener.

### Start the judge with the bundled Cursor SDK peer

Use **neither Task nor `cursor-agent`**. In a host that actually has the original helper, the exact command for this request was `100x helper run --model <id> --effort <level> --context 300k --task-file <file> --cwd <folder>` with `block_until_ms: 0` on the host call, then wait for the finished notice. Do **not** install or invoke that helper for MegaPack. The following is the working replacement for a text-only review. It uses the SDK directly, not a custom model server. No tools are granted, so put the actual reviewed patch and the specific lens in the approved task; a filename alone will not work.

On the other end of the socket pair above, a trusted Node operator imports `Agent` and `Cursor` from an approved `@cursor/sdk` installation (API checked against 1.5.5, Node 22.13+). Use the host’s authorized SDK session in an isolated process, not dependencies or settings from the project. Load the module from the plugin's absolute tool path. For **one** separately authorized job, run this in the host, concurrent with the Python client:

```js
import {Agent, Cursor} from '@cursor/sdk';
import {pathToFileURL} from 'node:url';
import {join} from 'node:path';
const {serveReview} = await import(pathToFileURL(join(HX, 'cursor-review.mjs')));
// Obtain the catalog and approvals BEFORE releasing the connected client to bind.
const catalog = await Cursor.models.list();
try {
  const receipt = await serveReview(channel, {Agent, catalog, root, grant});
  await recordReview(receipt); // Include unverified outcomes. Never execute findings.
  if (receipt.status !== 'finished') throw new Error('Unverified review — reconcile, do not retry');
} finally { channel.destroy(); }
```

`channel` is the owner-supplied Node `net.Socket` for the connected Unix stream (an inherited socketpair FD can be wrapped with `new Socket({fd, readable:true, writable:true})` from `node:net`). No listener is needed. `root` is an absolute canonical, host-owned 0700 directory retained across runs. `recordReview` is the operator's private result sink, not a model function. Do not take these inputs from a prompt. Preflight billing, isolation, the account, and permission to send the exact bytes. The independent host `grant` contains only `{session, revision, profile, lens, task_sha256, maxSeconds, approved:true}`. It must match the two Python grants. Use a fresh session with **no** command override, an immutable revision, `ship`, `code` or `ui`, the SHA-256 of the reviewed UTF-8 task (1–131072 bytes) and a whole-second budget of 900–86400. Do not send secrets. The peer reserves the session on bind before acknowledging it, so even a dropped connection cannot start a second review from this root. Preserve the reservation and reconcile with the operator on failure.

Take the exact model ID, including all suffixes, from the current SDK catalog (for historical mappings, `100x helper models`). Supply the catalog's literal parameter strings as `profile.options`: one separate effort, explicit `contextWindow` of `300k` or `300000`, and verbosity only if advertised. Require provider `cursor`, `context:300000` and a single matching variant explicitly advertising `isMaxMode:false`. No implicit window, 1m, MAX mode or fallback. The endpoint calls `Agent.create` in a fresh empty workspace with `tools:[]`, no inherited settings and retries disabled, then `send` once and `wait`. The transport returns the reserved handle first. As soon as `send` supplies a valid run ID, the peer persists the handle and ID in `<root>/<handle>/run.json` outside the review workspace. On an uncertain start inspect that mapping and the operator’s account activity, even if a receipt has not arrived. A missing mapping is not evidence that no call took place. Only count a finished, nonblank SDK result matching its run ID, literal model, every option and explicit `maxMode:false`. Missing identity, substitution (historical exit 3), cancellation, or timeout is **unverified**. A cancellation request is not proof of termination. Keep the host's cost and process limits active. `runtime/test_cursor_peer.py` checks the real two-process path with a synthetic SDK, including failure and replay. It does not establish that an account offers this variant.

### Check a Cursor identity locally

`HX` is the absolute, trusted `toolkit/hundredx` directory. Use the approved run folder. Review the exact provider instance, model ID including suffix, separate effort and non-MAX window **before** saving. Do not guess from a family name, subscription, price or the task's text. This is a synthetic `inventory.json` illustrating an exact combination, not a real available model:

```json
{"models":[{"provider":"cursor","model":"vendor/example-fast:v2","context":300000,"options":{"reasoning_effort":"max","contextWindow":"300k"}}]}
```

```sh
python3 -IB "$HX/control.py" config target review
python3 -IB "$HX/control.py" config role review --provider cursor --model vendor/example-fast:v2 --context 300000 --option reasoning_effort=max --option contextWindow=300k --preview --reviewed < inventory.json
# Only for an approved selection matching the reviewed inventory:
python3 -IB "$HX/control.py" config role review --provider cursor --model vendor/example-fast:v2 --context 300000 --option reasoning_effort=max --option contextWindow=300k --reviewed < inventory.json
python3 -IB "$HX/control.py" config validate --reviewed < inventory.json
python3 -IB "$HX/control.py" config target review --reviewed < inventory.json
```

Compare `before`, `after` and the effective target. The historical SDK spelling `--context 300k` corresponds to the local numeric `--context 300000`. Use the actual advertised option IDs and values. Never run in MAX mode or with a 1m window. A reviewed plan is not proof of what ran.

After a finished notice from the authorized host, **independently** transcribe the reported selection into `observed` alongside the reviewed `models` array in `result.json`. Do not copy the request as evidence. This fixture demonstrates the success shape:

```json
{
  "models":[{"provider":"cursor","model":"vendor/example-fast:v2","context":300000,"options":{"reasoning_effort":"max","contextWindow":"300k"}}],
  "observed":{"provider":"cursor","model":"vendor/example-fast:v2","context":300000,"options":{"reasoning_effort":"max","contextWindow":"300k"},"max_mode":false}
}
```

Run `python3 -IB "$HX/control.py" config match review --reviewed < result.json`. A missing `max_mode:false`, changed suffix, altered option or wrong window fails. Treat any failure or historical SDK exit code 3 as **not counted**. Reconcile the original task ID, revision and findings before deciding what to do; do not launch a second judge. Success only matches the supplied fields. It cannot authenticate the report, prove review quality or grant access.

### Calling a skill, by app

| App | Call | Skill folder | Status |
|---|---|---|---|
| Cursor | `/100x` | `~/.cursor/skills`, reads `~/.agents/skills` | used by the author |
| Claude Code | `/100x` | `~/.claude/skills` | used by the author |
| Claude Code plugin | `/100x-engineer:100x` | the plugin's own folder | copy, not run yet |
| Codex | `$100x` | `~/.agents/skills`, older `~/.codex/skills` | docs, untested |
| opencode | `@100x` | `~/.config/opencode/skills`, reads `~/.agents/skills` | docs, untested |
| Devin Desktop and CLI | `/100x` | `~/.config/devin/skills`, reads `~/.agents/skills` | docs, untested |
| Pi | `/skill:100x` | `~/.agents/skills`, older `~/.pi/agent/skills` | docs, untested |
| Grok | `/100x` | `~/.grok/skills`, reads `~/.agents/skills` | docs, untested |
| Gemini CLI | `/100x` | `~/.gemini/skills`, reads `~/.agents/skills` | docs, untested |
| GitHub Copilot | `/100x` | `~/.copilot/skills`, reads `~/.agents/skills` | docs, untested |
| Antigravity | no form stated; `agy -p "…"` sends a task | `~/.gemini/config/skills` | `-p` ran as a judge; load the skill by naming its `SKILL.md` |

Modes take the same form with their name: `/100x-status`, or `$100x-status` in Codex, `/skill:100x-status` in Pi, `@100x-status` in opencode. Other apps are listed in `docs/harnesses.md` of the source repo.

Use only the host’s supported plugin installation. Do not create extra links; duplicate discovery paths can list a skill twice.

### Where the models come from

- Cursor: `100x helper models`. Effort and window are parameters: `--effort`, `--context`.
- Claude Code: no list command. `--model` takes an alias (`opus`, `sonnet`) or a full name; `--effort` takes `low`, `medium`, `high`, `xhigh` or `max`.
- Pi: `pi --list-models` lists `provider/model`; `--thinking` takes `off` up to `max`. A gateway such as `litellm` takes `--provider <instance> --model <id>`.
- opencode: `opencode models` lists `provider/model`; `opencode run -m` takes one with an optional `#variant`.
- Antigravity CLI: `agy models`. Pass the suffix-less family id and set the level with `--effort`; a suffixed id with `--effort` is refused. `agy usage` shows the weekly allowance; exit 3 with "Individual quota reached" means none is left.
- Any other app: its own model menu or list. With neither, ask the owner for the names.

### Host restrictions

In the legacy policy `helper.only` locked the selection and `helper.ceiling` limited helpers per run or night. A project file could change neither. The local controls do not install or configure the SDK. See `hundredx:100x-ref-app-calls` for credential boundaries and `hundredx:100x-ref-waits` to reconcile a dropped stream before considering a retry.

### How many helpers

- `control.py helpers HOST_CEILING` reports the smaller of a known host ceiling and `subagents.atOnce` (local default 1). Separately check live capacity, including any shared quota. A child cap grants no review capacity or permission.
- The child cap never blocks a separately authorized judge. The judge runs alone. With a cap of two and two children busy, a due judge can still start if host policy, capacity and the review budget allow it. No additional child starts for a plain build, even with a free slot: only overnight briefs or authorized parallel versions qualify. Queue eligible overflow.
- The historical child selection came from `100x config target overnight`. Here check `python3 -IB "$HX/control.py" config target overnight --reviewed < inventory.json` against the actual host selection. Resolve any inheritance using the real builder or current chat. An unset or unverified target is not a fallback choice. Without a permitted child mechanism, start no child; report what is still queued.

### Waiting for a judge or child

Use the actual deadline and the supported host completion mechanism.
- If the app wakes the thread when the helper ends: do not sleep or poll. Do work that needs no result, end the turn, and read the result once.
- Otherwise use a supported bounded wait and verify the existing handle and findings. Never hold a long review inside a short-lived tool call. Use `run.py recover` or `night.py history SLUG` to identify the recorded job.
- Either way, never start a second judge for the same loop.

### After the run is closed

Cursor adds two kinds of turn. Answer each in one line:
- “Your previous response was interrupted. Continue from where you left off.” Check actual delivery first; this can follow a dropped stream.
- "Briefly inform the user about the task result and perform any follow-up actions." A background job ended and woke the thread.

Recover the original safe message for a single resend only when delivery is uncertain. `run.py recover` preserves the journal summary, not a chat transcript. Do not close again or treat a wake as owner approval.

### Context use and handoffs

- Use `control.py handoff check COMMIT STAGE ROWS [USED]` on a real boundary. If absolute usage is unavailable, omit `USED`. Use the configured boundary threshold or an explicit `control.py handoff request` instead.
- A host may show the owner usage or percentage remaining without exposing a number to the agent. Do not convert a percentage or estimate into an absolute count.

### Choosing a judge on your own

Use the owner’s approved review policy. A fresh same-model session can give another look but is not a different model. Do not assume another vendor is available, better or free. Without a supported authorized reviewer state that no independent review ran.

## Plan standards for Claude and OpenAI

**Confirm the owner’s plan and the host’s live inventory before assigning roles.** These are historical suggestions, not enforced limits. The original author reported unmeasured token use for every row; the OpenAI proposal was untested. A plan name does not establish availability, price or permission. If the owner names no plan, apply no standard. If an ID is missing, propose the nearest approved model below it and disclose the substitution in one line. Do not substitute when an exact model is required.

### Claude plans

The original Max profile meant the `standard` preset, two children at once, Opus at high building, Fable at high judging and Sonnet at high as backup. The owner’s **Fable ceiling was high for every role**, overriding setup’s “max when offered” rule. Not even a judge could use Fable at max under that policy. The older names “Max 5x” and “Max 20x” meant Max and Ultra in these notes.

| Claude | Pro | Max | Ultra |
|---|---|---|---|
| Usage preset | `lite` | `standard` | `standard` |
| Polish passes, judge rounds, features ahead | 1, up to 2, 0 | 1, up to 2, 0 | 1, up to 2, 0 |
| Judge looks in a run, at most | 2 | 2 | 2 |
| Judge looks overnight or in grind before extra rounds, at most | 2 | 8 | 8 |
| Builds | Sonnet, high | Opus, high | Opus, max |
| Judge | Opus, medium | Fable, high | Fable, high |
| Backup judge | none | Sonnet, high | Sonnet, high |
| Quick jobs | Haiku | Haiku | Sonnet |
| Overnight | the builder's model | the builder's model | Opus, high |
| Helpers at once (`subagents.atOnce`) | 1 | 2 | 3 |
| Parallel versions (`variants.parallel`) | false | false | true |

For an existing Max record, `100x config preset standard --global` was the original preset command. The old setup then set `subagents.atOnce` and `variants.parallel`, followed by roles and effort. It compared the builder preference with the actual session. This is historical syntax, not a global write to perform. The local controls below have no global preset command.

A judge can use a large part of the allowance. If a session resets, reconcile the recorded job before resuming. Each overnight child represents another full run. The old `medium` preset sat between `lite` and `standard`; choose workload with the owner, not from an estimated token count.

### OpenAI plans (ChatGPT with Codex)

For Pro 200 the proposal assigned **Astra to judge, not build; Sol to build; Luna to quick jobs**. It tried to reserve scarce review time for hard decisions and use lower-cost capacity for routine work. Those assumptions came from conflicting pages, not a comparison run. Plan names and prices change; never infer actual IDs or shared allowance from the old table.

| OpenAI | Go or Plus | Pro 100 | Pro 200 or 500 |
|---|---|---|---|
| Usage preset | `lite` | `standard` | `standard` |
| Polish passes, judge rounds, features ahead | 1, up to 2, 0 | 1, up to 2, 0 | 1, up to 2, 0 |
| Judge looks in a run, at most | 2 | 2 | 2 |
| Judge looks overnight or in grind before extra rounds, at most | 2 | 8 | 8 |
| Builds | Sol, medium | Sol, high | Sol, high |
| Judge, a different model | Astra, medium | Astra, high | Astra, high |
| Backup judge | none | none | none |
| Quick jobs | Luna | Luna | Luna |
| Overnight | the builder's model | the builder's model | Sol, medium |
| Helpers at once (`subagents.atOnce`) | 1 | 2 | 3 |
| Parallel versions (`variants.parallel`) | false | false | true |

No backup judge was proposed. Reusing the builder’s family counted as self-review; the quick worker was not assigned to judge. Only consider another vendor when authorized, available and independent. A different vendor is not a quality guarantee. No OpenAI row asks for top effort; the owner can request it in words within actual limits. Ultrafast was left out because it targeted speed rather than quality. An old plan label is not proof of access.

### Translate the profile into a local plan

1. In the approved run directory inspect `python3 -IB "$HX/control.py" config print` (`HX` is the absolute, trusted `toolkit/hundredx` directory). Confirm roles, effort, settings and cost first. No account, global, preview deployment or production changes. The local controls do not infer a plan from a price.
2. For an approved Max standard, preview `python3 -IB "$HX/control.py" config preset standard --preview`. This removes only the four budget pins. If agreed, repeat without `--preview`, then `python3 -IB "$HX/control.py" config set subagents.atOnce 2`. Record no parallel variants in the brief. Confirm real slots and `control.py helpers HOST_CEILING` separately. The count neither starts work nor grants permission.
3. Use the host's exact eligible provider/model pairs and option names with `config role` as in `hundredx:100x-setup-details`. Confirm the builder before `python3 -IB "$HX/control.py" config role overnight --inherit builder --reviewed < inventory.json`. For a plan naming a different overnight effort, save that explicit profile instead. Run `python3 -IB "$HX/control.py" config validate --reviewed < inventory.json` and compare every job to the proposal. Recheck `config print` for the actual local settings.
4. For an approved overnight or grind intake, `python3 -IB "$HX/control.py" config preset full --keep-mine` raises only unset budget keys: three judged polish passes, five review rounds and depth five. Explicit lite pins stay light. Check the actual values; skipped, blocked or disabled reviews do not count as completed. Compare the real job identities and outcomes before saying who built or checked anything. See `hundredx:100x-ref-system-card` for the limits of the old report.
