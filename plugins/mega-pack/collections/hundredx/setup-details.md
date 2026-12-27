<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Details for setting up models

## Options, routing and plan choices

**“Codex judges, reasoning_effort high; overnight has no model of its own.”** Codex names an app, not an exact pair. Before writing, show the proposed jobs and scope, confirm the host's provider instance, exact model ID, literal option ID, effort, non-MAX context and current chat selection. Resolve any custom judge override first. Wait for the owner's approval. Without the catalog or confirmation, write nothing. Do not substitute `effort` for `reasoning_effort`, infer a suffix or assign the judge to overnight.

### First setup on a tight usage budget

Separate choosing models from limiting work. An account price does not identify either. When an OpenAI plan is named, show the family proposal (Sol for builds, Astra for review, Luna for quick work) alongside the actual eligible choices, not fabricated version IDs. With permission to save roles, select the newest eligible version the app lists for each approved family unless the owner pins another. No inventory or no approval: no role writes.

Offer one line: “A normal run already has at most two judge looks. Say lite to keep overnight work and grinds that light too.” A budget complaint isn't consent. Only after an explicit lite choice, preview and apply the project preset below (`python3 -IB "$HX/control.py" config preset lite`, the local `100x config preset lite` equivalent). The approval is for the preset alone. Compare roles and review settings before and after, including the empty-config case. On success reply: “Lite saved here. Your models and judge are unchanged.” If verification fails, report the discrepancy instead.

### Model lists and scope

From the approved project, `HX` is the absolute installed `toolkit/hundredx` directory. Start with `python3 -IB "$HX/control.py" config print`. Review the host's own model list or approved catalog for this account. Check current entitlement, availability and cost separately. Historical list sources include `100x helper models` in Cursor, `pi --list-models`, `opencode models` and `agy models`; an installed app alone proves no access. Do not run a launcher from PATH, fetch account data, install anything or import the host's settings.

Save only local preferences in `.megapack-100x-control.json`. For a global request report the limitation rather than quietly changing scope. Historical `100x config print --sources` distinguished global `~/.100x/config.json` from local `.100x/config.json` overrides. The bundled tool reads neither. It cannot start a judge, grant a plan, remove a custom override or change the current chat.

### The question

Ask only the applicable unresolved question, one at a time. These are historical suggestions, not current catalog facts.

```text
Which plan are you on? Pick one, or write whatever you want.

Pro    Sonnet builds, Opus judges. Always light, overnight too.
Max    Opus builds, Fable judges. More looks only overnight or in a grind.
Ultra  Opus at max builds, Fable judges. The same, with 3 helpers at once.

Or in your own words, for example:
Sonnet max builds. Opus max judges. The small fast one does quick jobs.
```

For OpenAI, distinguish the following proposal from OpenCode Go. If “Go” is ambiguous, ask which one first.

```text
Which plan are you on? Pick one, or write whatever you want.

Go or Plus  Sol builds, Astra judges. Always light, overnight too.
Pro 100     Sol builds, Astra judges. More looks only overnight or in a grind.
Pro 200+    Sol builds, Astra judges. The same, with 3 helpers at once.

Or in your own words, for example:
Sol high builds. Astra high judges. Luna does quick jobs.
```

For OpenCode Go or other apps, apply no plan standard:

```text
Which models should do which job? Answer any way you like. Example:

Sonnet max builds. Opus max judges.
Codex extra high overnight, and backup judge.
The small fast one does quick jobs.
```

### Options and pairs

The following is a **synthetic** working `inventory.json` for the example, not a claim about available models. Prepare the real allowlist only from reviewed non-sensitive information. Use one complete combination per row; never mix options from different rows. No credentials, shell text or extra fields. `chat` must be an observed combination also listed in `models`.

```json
{
  "models": [
    {"provider":"fixture","model":"judge-v2","context":200000,"options":{"reasoning_effort":"high"}},
    {"provider":"fixture","model":"build-r3","context":180000,"options":{"effort":"2"}}
  ],
  "chat": {"provider":"fixture","model":"build-r3","context":180000,"options":{"effort":"2"}}
}
```

Preview and inspect the previous job. After approval, use the **same pair** with `--option reasoning_effort=high` exactly as listed. Repeat `--option` once per additional supported, advertised option. Never append a command or turn an ID into shell syntax. Compare `before`, `after` and the resolved `target`; check each exit status before proceeding.

```sh
python3 -IB "$HX/control.py" config target review
python3 -IB "$HX/control.py" config role review --provider fixture --model judge-v2 --context 200000 --option reasoning_effort=high --preview --reviewed < inventory.json
python3 -IB "$HX/control.py" config role review --provider fixture --model judge-v2 --context 200000 --option reasoning_effort=high --reviewed < inventory.json
python3 -IB "$HX/control.py" config validate --reviewed < inventory.json
python3 -IB "$HX/control.py" config target review --reviewed < inventory.json
```

A bare `config validate` checks only local structure and limits. `--reviewed` reads the supplied list on stdin and tests exact membership. Recheck the actual first completed job against the selection. `CONTROL.md` lists the supported options; an unsupported one blocks the mapping. Old `config set review.target PROVIDER MODEL EFFORT CONTEXT` records four values but cannot encode a different option name. Never treat that record as proof of `reasoning_effort`.

### Jobs with no model of their own

Inspect `python3 -IB "$HX/control.py" config target overnight` first. If unset and no change was requested, leave it untouched. Verify inheritance with the host. Show **“Overnight: Sonnet, same as this chat”** only if the actual model is Sonnet and the job follows it; use the observed name otherwise, or “Overnight: unverified” if unknown. `null` alone proves neither inheritance nor permission to launch.

To record **explicitly approved** inheritance instead of guessing it, use:

```sh
python3 -IB "$HX/control.py" config role overnight --inherit chat --reviewed < inventory.json
python3 -IB "$HX/control.py" config target overnight --reviewed < inventory.json
python3 -IB "$HX/control.py" config validate --reviewed < inventory.json
```

For the fixture this resolves to `build-r3`, effort 2, not `judge-v2`. To follow a configured builder use `--inherit builder` instead; first confirm the builder. Read the resolved selection again on every chat change. Local inheritance cannot override a host lock. An authorized `config unset overnight.target` removes the local choice; it does not reset the host.

### Newest versions

For a named OpenAI plan, **show families** (for example Sol builds, Astra judges, Luna handles quick work). For each approved family write the newest **eligible version listed by the app**, using its complete provider/model pair and actual option spelling. Use catalog version information, not string sorting, a guessed ID, or a bare family label. An exact owner pin wins. If the newest eligible variant is ambiguous or missing, stop before that write. A $20 price does not establish a plan or a model list. See `hundredx:100x-ref-plans` for the historical proposals. For Claude Max, Fable's ceiling was high in every role, never max.

**Worked selection, not a model recommendation.** Suppose the approved review family has releases 9, 10 and 11 in the app’s catalog. The current account can use 9 and 10, but not 11. With no pin, propose release 10 by the catalog’s release order, **not** whichever string sorts last. With a pin to 9, leave it at 9. Keep family, release order and entitlement notes separate from the exact inventory schema. In this separate synthetic `eligible.json`, the newest eligible row is `fixture` / `judge-r10`, 200000 context, `reasoning_effort=high`:

```json
{"models":[
  {"provider":"fixture","model":"judge-r10","context":200000,"options":{"reasoning_effort":"high"}},
  {"provider":"fixture","model":"judge-r9","context":200000,"options":{"reasoning_effort":"high"}}
]}
```

Preview against that reviewed file, not the earlier inventory:

```sh
python3 -IB "$HX/control.py" config role review --provider fixture --model judge-r10 --context 200000 --option reasoning_effort=high --preview --reviewed < eligible.json
```

The preview must match that complete row. A missing row or wrong effort stops the change. Repeat the selection separately for each requested role. Save only approved real rows with the process above, never these fixture IDs. A preview neither ranks versions nor proves availability. A plan price alone warrants the lite **offer**, not a preset or a role write.

### Judge and backup routing

Check host overrides, locked selections and real completion first. An existing `review.command` can still select the judge regardless of a saved model: stop and ask whether to keep it or remove it in its actual scope. A fallback needs its own approved pair; consider it only when the first judge **could not start**, never for an interrupted stream, an unfavorable finding or a model mismatch. A missing fallback means none. The historical `100x review-call` described routing, not evidence of a finished review.

### Quick jobs and the builder line

Mockup and wrapup stay in this chat. Compare the quick preference in one line. Stage 0 compares the builder's preference with the actual session; it does not send the builder setting anywhere. One or two available child slots say nothing about judge capacity.

### Small plans

For a small or $20 plan, short usage or a request for lower cost, offer exactly one line and **write nothing yet**:

> A normal run is already light, at most two judge looks. Lite keeps overnight runs and grinds that light too. Say lite to turn it on.

Only after the owner says **lite**, use the local equivalent of the historical `100x config preset lite`:

```sh
python3 -IB "$HX/control.py" config print
python3 -IB "$HX/control.py" config preset lite --preview
python3 -IB "$HX/control.py" config preset lite
python3 -IB "$HX/control.py" config validate
python3 -IB "$HX/control.py" config print
```

Verify one polish pass without a polish judge, two ordinary review rounds and depth zero. Verify the same roles, helper limit and review enablement as before. This pins the ordinary budget, not approval for extra work. Say in one line: “Lite saved for this project. The models and the judge stay as they are.” No model is installed or chosen by lite. If model selection was also requested, confirm and save those jobs separately.

### Examples

- Local role names are `builder`, `review`, `fallback`, `quick` and `overnight`. For a reviewed `builder` matching this chat, `python3 -IB "$HX/control.py" config role builder --inherit chat --reviewed < inventory.json` uses the fixture above. Use `config role quick --inherit builder --reviewed` only after that builder is confirmed.
- A Cursor profile needs exactly `--context 300000`. If listed, include the literal `--option contextWindow=300k` as well as the advertised effort. No MAX mode or 1m context. Effort named `max` is separate.
- Historical syntax only: `100x config role <role> --provider <instance> --model <id> --option <id=value> --global` (or `--local`); `100x config role quick --clear --local` cleared that override. These examples do not write local profiles.

### Words

Use the owner's display names for Builds, Judge, Backup judge, Quick jobs and Overnight. Report the effective scope, unsaved choices and any difference between preference and actual run. The owner's settings take priority over plan suggestions, within real host and project restrictions.
