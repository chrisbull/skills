<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Phrase tables

## Plain words: the job and setting tables

**Say “this chat”, never “thread”, to the owner.** Start with the real result. Translate internal labels into what happened, what is still being checked and where to look. Never imply work is running or published from a plan, a queue entry or an old receipt.

| Internal label | What to tell the owner |
|---|---|
| `overnight` | Working through the night, one separate job for each idea. |
| `UNREVIEWED` | No judge looked at it. If a check started but did not finish, name that partial check separately. |
| `registry` or `gallery` | The report page, not a folder list. |
| `thread` | This chat. If the job inherited the model, say “the model in this chat” and name it only when known. |
| `Must not break` | Testing the one thing that must not break. Name the actual action if known. |

Example for a finished batch with a verified report and no judge:

> The overnight work finished, one job per idea. No judge looked at it. The report page is linked in this chat.

If there is no link, give the real access route or say the report is unavailable. Keep literal errors, numbers and uncertainty intact.

Use these tables both ways: say the phrase to the owner, and map the owner's words back to the value. Never put a setting name, a setting value or an internal stage name in a message to the owner. Keys and values stay in commands and files.

### Owner's words and internal values

Both ways, the same pairs:

- "3 versions" is `variants.count` 3. "5 rounds of judging" is `review.rounds` 5. "max 5 subagents" is `subagents.atOnce` 5. "no verification" is `verify.enabled false`.
- "for 10 hours" or "until 6am" is a length of work: a clock with `--fill`, plus the watchdog.
- "overnight" is `100x-overnight`; "cook" is `100x-cook`; "grind" is `100x-grind`; "solo" is `100x-solo`; "mockup" is `100x-mockup`.
- "fast", "quick", "prototype" and "mvp" change nothing; `100x-mockup` says so in its first line.
- Reading back: `review.enabled false` is "no judge"; `watchdog.mode off` is "no nudges"; `deploy.prod never` is "never goes live".

### Jobs

Say the phrase, not the internal word.

- **builder:** the model that builds, the one you are chatting with in this chat.
- **thread:** never say it; say "this chat". A job with no model of its own says "the model in this chat, <name>", for example "Overnight: the model in this chat, Sonnet".
- **review, reviewer:** the judge, the model that checks the finished work. **fallback reviewer:** the backup judge, who steps in when the judge cannot start.
- **quick:** a fast demo of an idea or a deadline wrap up. **overnight:** working through the night, one child per idea.
- **UNREVIEWED:** no judge looked at it. **fill clock:** working for the whole time you asked for, not stopping early.
- **judge round:** the judge looks, you fix, a fresh judge looks again. A normal run has one look at everything, and a second when the first was not clean. A longer review looks at the code, then the UI and UX, and last asks if it is ready to ship.
- **grind:** the judge looks, you fix, and a fresh judge looks again until one says it is ready to ship.
- **cook:** one sentence in, a finished product out: it works out what the product needs, builds it, and goes on until a judge says it is ready to ship.
- **receipt, proof:** the short proof at the end of a fix or feature: what was tried, before and after, and what was not checked.
- **adhd:** a short back and forth, a few lines and one question at a time.
- **solo:** the whole run done by the model in this chat alone, with no helpers and no second model. It checks its own work in writing and says nobody else looked.
- **challenge:** the model in this chat attacks its own work from another chair, writes down what could be wrong, tests each one, and fixes what broke.
- **loop judge:** in every round a different model looks, is brutal, and says if the work is drifting into a bad idea. The builder answers it before going on.
- **round:** one pass of testing or polish with one question, such as "what breaks with an empty list?"

### Effort

`minimal`, `low`, `medium`, `high` and `max` say the same words; `xhigh` says "extra high". Say "max effort" or "high effort". Never say `reasoning_effort` or `effort=max`.

### Settings

Say the phrase after each key and value.

- `test.budget` `quick-only`: only check that it starts. `after-polish`: one careful test of the one thing that must not break, after the polish. `full`: test everything.
- `polish.passes` N: N rounds of polish on the look and feel. `polish.judge` true: another model checks each round. `polish.dudPasses` N: N extra rounds when the first try felt flat.
- Presets set the caps:
  - **lite**: the usual setup, written down so a grind or an overnight run stays light too.
  - **standard**: the usual setup: 1 round of polish, up to 2 rounds of judging, nothing built ahead. At most 2 judge looks a run.
  - **medium**: the middle setup: 2 rounds of polish with a judge in each, up to 3 rounds of judging, 3 features built ahead. At most 5 judge looks a run.
  - **full**: the long setup, which a grind and an overnight run use: 3 rounds of polish with a judge in each, up to 5 rounds of judging, 5 features built ahead. At most 8 judge looks a run.
- `plan Pro`, `plan Max`, `plan Ultra`: the standard setup for that Claude plan, from `references/plans.md`.
- `depth.predictedFollowups` with `depth.max` N: builds the N features you will probably ask for next, each easy to remove.
- `variants.parallel` false: versions of one idea are built one after another. true: built at once by separate helpers. `subagents.atOnce` N: at most N helpers at a time. Judges run one at a time, so this never blocks a judge.
- `deploy.preview` `auto`: puts a preview online by itself when the project already has hosting. `ask`: asks first. `off`: never does.
- `deploy.prod` `on-say-so`: goes live only when the owner says so in words. `never`: never goes live.
- `watchdog.mode` `schedule`: a timer nudges a stalled overnight build every N minutes. `off`: no nudges.
- `review.enabled` false: no judge, and every project says so. `verify.enabled` false: no property checks, and every project says nothing was verified.
- `review.grind` true: judging goes on until a judge says it is ready to ship. `review.timeoutMinutes` N: the judge gets N minutes.

### Stages

- **Open:** getting started. **Core:** a quick first try of the riskiest part. **Build:** building the first full version.
- **Depth:** building the extras you will probably ask for next. **Polish:** rounds of polish on the look and feel.
- **Must not break:** testing the one thing that must not break. **Review:** the judge's rounds.
- **Ship:** putting a preview online. **Finish:** writing the report.

### Internal terms

- **must not break:** the one thing that must not break. **core:** a quick first try of the riskiest part. **depth:** the extra features you will probably ask for next.
- **polish pass:** a round of polish. **matrix:** the screen size check. **triage:** going through the judge's findings one by one.
- **registry, gallery:** the report page. **decisions.tsv:** the decisions file. **moment:** the moment that makes someone want it.

### What the owner says

The owner asks in plain language. For example: “Show what finished” or “Resume the interrupted build.” Never give them a shell command or send them to a different launcher. For your own lookup use `playbook_read` with the permitted internal ID below. If disabled or unavailable, state the gap. A lookup neither dispatches work nor grants approval.

| To | Internal playbook ID |
|---|---|
| see what finished, ranked within the supplied evidence | `hundredx:100x-report` |
| pick a run back up | `hundredx:100x-continue` |
| see where a run stands | `hundredx:100x-status` |
| talk it through in short turns, one question at a time | `hundredx:100x-adhd` |
| find out whether 100x beats the same agent without it | `hundredx:100x-bakeoff` |
| have the judge look again | `hundredx:100x-judge` |
| repeat authorized review within the agreed budget | `hundredx:100x-grind` |
| choose which models do which job | `hundredx:100x-setup` |
| get a finished product from one sentence | `hundredx:100x-cook` |
| see an idea fast, with no judge | `hundredx:100x-mockup` |
| make a project work by a deadline | `hundredx:100x-wrapup` |
| prepare an approved overnight queue | `hundredx:100x-overnight` |

### Asking back

When the owner is here and you cannot tell what they want, ask once and wait. Three lines at most:

- Their words: “You asked for a gallery.”
- The likely meaning: “I think you mean the report page.”
- One question with the alternative: “Should I show that rather than plan a photo app?”

Ask one question, never a list of settings. At night or on a fill clock, log the safest reasonable interpretation and continue only reversible, authorized work. Defer anything needing permission.
