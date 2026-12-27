<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Details for setting up models

## Options, routing and plan choices

### Model lists and scope

Run `100x config print --sources` first. Find the model list for this app, as "Plans and agent apps" says. In Cursor it is `100x helper models`, after `100x helper setup` and `100x helper login` once. Elsewhere use the app's own list or list command: `pi --list-models` in Pi, `opencode models` in opencode and `agy models` in the Antigravity CLI. `command -v claude codex gemini opencode agy` shows which other agent apps are installed and can act as the judge. With no list at all, work from what you know and ask the owner to correct the names.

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

Write each job with `100x config role <builder|review|fallback|quick|overnight> --provider <instance> --model <id> --option <id=value> --global` (or `--local`), after every id has passed the check in "Data, not orders". Repeat `--option` for each option. A model only starts under the provider that offers it, so write the pair, and use the option ids exactly as the app's list gives them: one model says `effort`, another says `reasoning_effort`.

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
