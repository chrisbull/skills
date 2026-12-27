<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Reading a thread's context use

## Reading a thread's context use

**Read the unit before using the figure.** Claude Code’s `context_window.used_percentage` is a percentage in the status-line input, not a token count and not automatically visible to the model. Do not turn it into tokens. Only a directly supplied `Token usage: X/Y` or equivalent verified absolute counter gives a usable X. Codex `/status` is a user view of remaining capacity; it does not guarantee a model-visible count. Never assume Cursor exposes an absolute count. When no count is actually supplied, omit the optional token argument and use recorded stage boundaries.

**Unknown is not zero.** Host documentation describes available interfaces, not an observation of what a live model read. Verify the effective window, current usage and scope independently. With no reliable count, omit `USED` from `control.py handoff check COMMIT STAGE ROWS [USED]`; use observed stage boundaries or an explicit `control.py handoff request`. Do not estimate tokens from elapsed time, use a plan maximum as actual usage or claim a token-triggered handoff.

Label app rows as documentation claims. They do not measure how much a model actually read in a live session. Keep observed counts separate and do not infer a remaining budget from an undocumented window.

A handoff can be triggered by a token number only if the thread can see one. Most apps do not give their model a usable count, so use `context.handoffAfter` (a count of boundaries) or an owner request (`100x handoff request`) instead. What is known, from the vendor pages named below and the app's own documentation, on 2026-12-21:

### What each app shows

- **Claude Code.** The owner sees usage with `/context`. A status line the owner configures can pass the thread `context_window.used_percentage`, a percentage rather than a token count. Through the Claude API, Claude Haiku 4.5 and Claude Sonnet 4.5 receive a `Token usage: X/Y` line after each tool call (Anthropic's "Context awareness" in [Context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows)). That X is a real used count, so pass it to `100x handoff check X`. Sonnet 4.5 is retired on Anthropic-operated platforms. No other Claude model receives the line, and a percentage is not a token count: do not turn one into tokens by assuming a window; check with no number.
- **Codex.** The owner sees remaining context capacity with `/status`, and `/statusline` can put model, context and limits in the footer. The model itself sees no count.
- **Cursor.** Its own docs do not state a context count the thread can read. Treat it as unknown.
- **Every other app** in [docs/harnesses.md](https://github.com/DeadInternetStudios/100x-engineer-skill/blob/main/docs/harnesses.md). Unknown. No source checked here says what its interface shows the thread.

### Unknown is not no

- "Unknown" is not "no". An owner who has a real absolute count for their app passes it to `100x handoff check <used>`; the CLI validates it. Without one, run `100x handoff check` with no argument.
- These rows record what the apps' documentation states, not what a model was measured reading in a live session.
