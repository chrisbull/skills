<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Plan notes and limits

## Plan notes and limits

**The active app’s list wins.** If a listed model is missing, propose the nearest available model below it. Use it only if the owner’s policy allows the substitution and say so in one line: “The app doesn’t offer [requested ID]; I’m using [approved lower ID].” An exact-model requirement, missing permission or uncertain ordering blocks that assignment. Do not silently substitute a backup.

**These standards are suggestions to confirm, not enforced limits.** No plan is auto-detected. The original guide says nobody measured the tokens for any row. All token budgets are unmeasured starting points. Verify the owner’s current plan, host inventory, effort options and remaining allowance; never promise a cost or number of runs from a plan name.

### Claude profile in the original guide

- Max proposed the standard preset, two children at once, Opus building at high, Fable judging at high and Sonnet as backup at high. The historical owner capped **Fable at high in every role**, even when setup offered max. That explicit ceiling outranked the generic setup default; it is not a claim about a current product limit.
- Several briefs mean several complete runs. The old lighter preset was `lite`; `medium` sat between it and `standard`. Confirm the actual workload and owner’s budget before choosing a lighter route.

### OpenAI profile in the original guide

- Plan names and prices change; the author said nobody had run these standards. For ChatGPT Pro 200 with Codex the untested proposal was **Astra judges, never builds; Sol builds; Luna handles quick jobs**. Judge and builder were both set to high. The intent was to reserve a smaller assumed allowance for review and use routine capacity for implementation. Those cost and strength assumptions are not measurements.
- No backup judge was specified. The proposal counted a fallback from the builder’s own family as self-review. Another vendor is an option only if available, permitted and actually independent. Otherwise report the gap.
- No OpenAI row requested the model’s top effort. The owner could request it in words, subject to actual availability and caps. Ultrafast was omitted because it targeted speed, not quality. Do not infer access from the profile.
- The source pages disagreed. Confirm judge, builder and quick-job availability separately before adopting this split. Do not treat old IDs, dates or shared-limit forecasts as current facts.

### Apply locally without a setup program

Use `hundredx:100x-ref-plans` to interpret the original rows. In the approved run directory, `python3 -IB "$HX/control.py" config print` shows per-run preferences (`HX` is the physical `toolkit/hundredx` directory). Compare the known host child ceiling with `control.py helpers HOST_CEILING`. That result is a cap, not a live capacity check or permission to launch. Record actual model IDs and effort from the host, compare the builder with the active session and disclose missing review. Leave deployment and account settings alone.
