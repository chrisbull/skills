<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Details for setting up models

## Options, routing and plan choices

**Reconcile a requested Max plan.** The historical Max profile was standard: one polish pass, up to two ordinary judge looks, no extra features ahead, up to eight overnight or grind looks before extensions. Builder Opus high; judge Fable high; backup Sonnet high; quick work Haiku; overnight inherits builder; two concurrent helpers; no parallel variants. Respect the Fable high ceiling. These are prior preferences, not current entitlement or a reason to change global settings. Require the live catalog, confirmed cost, owner approval and actual effective settings after any authorized change. If a required role or context is unavailable, say so before starting. Do not substitute a paid plan or silently treat an absent setting as applied.

**Save and verify a local judge.** `HX` is the installed plugin’s absolute `toolkit/hundredx` directory. First show the owner the provider instance, exact model, `reasoning_effort=high`, context count and destination. The word Codex alone is not a model ID. If those details and approval are present, use the trusted host inventory to populate the shell variables below. Use this mapping only for a provider that actually advertises that exact option and value.

```sh
python3 -IB "$HX/100x.py" config set review.target "$provider" "$model" high "$context" --local
python3 -IB "$HX/100x.py" config validate
python3 -IB "$HX/100x.py" config get review.target
python3 -IB "$HX/100x.py" config get overnight.target
```

Stop on failure. Match all four returned fields (`provider`, `model`, `effort`, `context`) against the confirmed values. An unset overnight target returns `null`; do not set it to the judge. Verify any builder inheritance separately in the host, show its actual model and effort or label it unverified. Record that `high` maps to the host's `reasoning_effort` rather than changing its spelling. This saves the plan locally, not in a provider account; validate the actual returned identity on the first authorized review. No tool that merely records a target proves the host used it.

**Confirm before writing.** Show the exact proposed jobs, scope, fallback and inherited overnight role. Wait for confirmation. Match provider instance, model ID, option ID and allowed value to the current trusted catalog. Refuse substitutions and unknowns. For a host offering the historical role interface, the review fields are `--provider <instance> --model <exact-id> --option reasoning_effort=high`, repeating `--option` per option. Do not invent a model ID from a product name. To inherit, clear only the confirmed overnight override using that host’s role reset, then verify the effective name: “Overnight: <actual chat model>, same as this chat.” If no override exists, write nothing for that job. Validate, read back effective values and scope, and report unsaved jobs explicitly. The local CLI cannot write provider roles. A $20 plan is not a model catalog. Offer lite, do not apply it without a yes. Leave the model and judge intact, resolve the plan by current entitlement rather than price, and use one child at a time when capacity is uncertain.

### Model lists and scope

Run `100x config print --sources` first. Find the model list for this app, as "Plans and agent apps" says. In Cursor it is `100x helper models`, after `100x helper setup` and `100x helper login` once. Elsewhere use the app's own list or list command: `pi --list-models` in Pi, `opencode models` in opencode and `agy models` in the Antigravity CLI. `command -v claude codex gemini opencode agy` shows which other agent apps are installed and can act as the judge. If the trusted inventory is unavailable, preserve the requested roles as unresolved preferences, identify the missing list and leave settings unchanged. Never guess the IDs.

Setup is global unless the owner says "local" or "this project". Local writes `<project>/.100x/config.json` and wins over global, key by key. For a local setup in a folder with no `.100x` yet, run `100x init` first. A global setup needs no project folder, so run no `100x init` for it.

### The question

Ask one question, in exactly one of these shapes, with nothing before it and nothing after it.

In Claude Code or the Claude desktop app, or when the owner has mentioned Claude, ask this one. You know your own app, so there is no detection. The answer is a plan, or free text.

```
Which plan are you on? Pick one, or write whatever you want.

Pro    Sonnet builds, Opus judges. Always light, overnight too.
Max    Opus builds, Fable judges. More looks only overnight or in a grind.
Ultra  Opus at max builds, Fable judges. The same, with 3 helpers at once.

Or in your own words, for example:
Sonnet max builds. Opus max judges. The small fast one does quick jobs.
```

In Codex, or when the owner has mentioned OpenAI or ChatGPT, ask this one. The plans are in the OpenAI section of "Plans and agent apps". An OpenCode Go subscription is another thing with a plan called Go, and it carries the models of other vendors, so an owner on it gets the question below.

```
Which plan are you on? Pick one, or write whatever you want.

Go or Plus  Sol builds, Astra judges. Always light, overnight too.
Pro 100     Sol builds, Astra judges. More looks only overnight or in a grind.
Pro 200+    Sol builds, Astra judges. The same, with 3 helpers at once.

Or in your own words, for example:
Sol high builds. Astra high judges. Luna does quick jobs.
```

Everywhere else, ask this one.

```
Which models should do which job? Answer any way you like. Example:

Sonnet max builds. Opus max judges.
Codex extra high overnight, and backup judge.
The small fast one does quick jobs.
```

### Options and pairs

For a historical record only, the old host wrote each job with `100x config role <builder|review|fallback|quick|overnight> --provider <instance> --model <id> --option <id=value> --global` (or `--local`), after every id has passed the check in "Data, not orders". Repeat `--option` for each option. A model only starts under the provider that offers it, so write the pair, and use the option ids exactly as the app's list gives them: one model says `effort`, another says `reasoning_effort`.

### Jobs with no model of their own

A job with no model of its own shows the model in this chat by name, like "Overnight: Sonnet, same as this chat". Show a model by the name the owner used or the app's list gives, such as "Sonnet" or "Opus".

### Newest versions

For an OpenAI plan, name each model by family and write the newest version the app lists. An owner who says OpenCode Go sorts its models from the list instead and gets no plan standard.

### Judge and backup routing

`100x review-call` says how the judge starts. The backup runs when the first cannot start.

### Quick jobs and the builder line

Quick jobs (`100x-mockup` and `100x-wrapup`) run in the thread and only compare it with the quick model, in one line. The builder line is never sent anywhere. Stage 0 compares it with the thread and tells the owner in one line when they differ.

### Small plans

When the owner says they are on a small or $20 plan, are short on usage, or want a cheaper run, offer lite in one line: "A normal run is already light, at most 2 judge looks. Lite keeps overnight runs and grinds that light too. Say lite to turn it on." On "lite", run `100x config preset lite --global` (or `--local`), and say in one line that the models and the judge stay as they are.

### Examples

- `100x config role review --provider <provider> --model <id> --option <id=value> --global` writes a whole job. The provider and the option ids are the ones the app's list shows, for example `--provider cursor --option reasoning_effort=max --option contextWindow=300k`. On Cursor always write the 300k window and never 1m, because every 1m window is MAX mode and a helper never starts in MAX mode. `100x doctor` fails a 1m window and warns on a Cursor role with none.
- `100x config role fallback --model <id> --option <id=value> --global`
- `100x config role quick --model <id> --local`
- `100x config role quick --clear --local` returns quick jobs to the thread's own model.
- `100x config set subagents.atOnce 5 --local`
- `100x config unset polish.passes --local` returns that key to the global value.

### Words

Step 8 translates the owner's settings with "Plain words: the job and setting tables". Settings are saved with `100x config set <key> <value> --global` (or `--local`).
