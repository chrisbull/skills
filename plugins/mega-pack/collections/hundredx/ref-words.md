<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Phrase tables

## Plain words: the job and setting tables

Use these tables both ways: say the phrase out to the owner, and map the owner's own words back to the value. Keys and values stay in commands and files.

### Jobs

Say the phrase, not the internal word.

- **builder:** the model that builds, the one you are chatting with in this chat.
- **thread:** never say it; say "this chat". A job with no model of its own says "the model in this chat, <name>", for example "Overnight: the model in this chat, Sonnet".
- **review, reviewer:** the judge, the model that checks the finished work. **fallback reviewer:** the backup judge, who steps in when the judge cannot start.
- **quick:** quick jobs, a fast demo of an idea or a deadline wrap up. **overnight:** working through the night, one child per idea.
- **UNREVIEWED:** no judge looked at it. **fill clock:** working for the whole time you asked for, not stopping early.
- **judge round:** the judge looks, you fix, a fresh judge looks again. A normal run looks once at everything, and again when the first look was not clean. A longer review looks at the code, then the UI and UX, and last asks if it is ready to ship.
- **grind:** the judge looks, you fix, and a fresh judge looks again, for as long as it takes until one says it is ready to ship.
- **cook:** one sentence in, a finished product out. It works out what the product needs, builds it, and goes on until a judge says it is ready to ship.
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
- `polish.passes` N: N rounds of polish on the look and feel. `polish.judge` true: another model checks each round of polish. `polish.dudPasses` N: N extra rounds when the first try felt flat.
- Preset **lite**: the usual setup, written down so a grind or an overnight run stays light too.
- Preset **medium**: 2 rounds of polish with a judge in each, up to 3 rounds of judging, 3 features built ahead. At most 5 judge looks a run.
- Preset **standard**: the usual setup, with 1 round of polish, up to 2 rounds of judging and nothing built ahead. At most 2 judge looks a run.
- Preset **full**: the long setup that a grind and an overnight run use: 3 rounds of polish with a judge in each, up to 5 rounds of judging, 5 features built ahead. At most 8 judge looks a run.
- `plan Pro, Max, Ultra`: the standard setup for that Claude plan, from the section "Plans and agent apps".
- `depth.predictedFollowups` with `depth.max` N: builds the N features you will probably ask for next, each easy to remove.
- `variants.parallel` false: versions of one idea are built one after another. true: built at once by separate helpers. `subagents.atOnce` N: at most N helpers at the same time. Judges run one at a time, so this never blocks a judge.
- `deploy.preview` `auto`: puts a preview online by itself when the project already has hosting. `ask`: asks before putting a preview online. `off`: never puts one online.
- `deploy.prod` `on-say-so`: goes live only when the owner says so in words. `never`: never goes live.
- `watchdog.mode` `schedule`: a timer nudges a stalled overnight build every N minutes. `off`: no nudges.
- `review.enabled` false: no judge, and every project says so. `verify.enabled` false: no property checks, and every project says nothing was verified.
- `review.grind` true: judging goes on after the usual rounds until a judge says it is ready to ship. `review.timeoutMinutes` N: the judge gets N minutes.

### Stages

- **Open:** getting started. **Core:** a quick first try of the riskiest part. **Build:** building the first full version.
- **Depth:** building the extras you will probably ask for next. **Polish:** rounds of polish on the look and feel.
- **Must not break:** testing the one thing that must not break. **Review:** the judge's rounds.
- **Ship:** putting a preview online. **Finish:** writing the report.

### Internal terms

- **must not break:** the one thing that must not break. **depth:** the extra features you will probably ask for next.
- **polish pass:** a round of polish. **matrix:** the screen size check. **triage:** going through the judge's findings one by one.
- **registry, gallery:** the report page. **decisions.tsv:** the decisions file. **moment:** the moment that makes someone want it.
