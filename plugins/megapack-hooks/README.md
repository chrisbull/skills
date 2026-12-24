# Mega Pack Hooks

Optional command hooks for Claude Code and Codex. **Off by default.** Installing skills does not register hooks. Installing this plugin alone does not opt in to its checks. No skill, package manager, Git executable, MCP server or background process is required.

- **SessionStart** adds a short router/doctor hint, reports npm, pnpm, Yarn or Bun lockfile markers in the launch directory and flags multiple managers. `resume` and `compact` also remind the agent to recheck unfinished work and test results. Neither skill is invoked automatically.
- **Stop** normally prints nothing. At turn end it warns about possible unfinished Git merge, rebase, am, cherry-pick or revert operations. It never blocks a stop or starts another turn. It skips recursive stops, subdirectories without `.git/`, linked worktrees (`.git` pointer files) and symlinks. A marker is a clue, not proof; check `git status` yourself. The warning repeats while the marker remains.

**These hooks only give hints.** The [`mega-pack` plugin](https://github.com/chrisbull/skills/blob/main/plugins/mega-pack/README.md#guards) has two guards that can block a call: commits, pushes and similar Git commands that skip Git hooks, and edits to a fixed list of linter and formatter configs. They use a separate switch, `MEGAPACK_GUARDS`, so `MEGAPACK_HOOKS=all` never turns them on. ECC's other hooks are [deferred](https://github.com/chrisbull/skills/blob/main/docs/megapack-scope.md#ecc-hooks) in both plugins.

## Try it without installing

Use a trusted checkout on macOS or Linux with a POSIX shell and `/usr/bin/python3` 3.9+ already working. On macOS check that the developer tools are present first. From the repository root:

```sh
p="$PWD/plugins/megapack-hooks"
/usr/bin/python3 -ISB "$p/hooks/session.py" --check claude
/usr/bin/python3 -ISB "$p/hooks/session.py" --check codex
printf '%s\n' '{"hook_event_name":"SessionStart","source":"startup"}' | \
  MEGAPACK_HOOKS=start /usr/bin/python3 -ISB "$p/hooks/session.py" SessionStart
```

`--check` compares the selected bundled manifest and commands with the expected adapter, checks the runtime and reports the switch in this shell. A nonzero exit means check the host name, Python and checkout. It cannot tell whether the host installed, trusted or launched a hook. For one Claude session, use `MEGAPACK_HOOKS=all claude --plugin-dir "$p"` instead of installing. Don't load the same plugin twice.

## Install and opt in

Choose your host. These are manual steps, not part of a sync or test. Use a durable checkout, not a temporary worktree. Review the two commands and `hooks/session.py` before trusting them.

**Claude Code**, from the repository root (skip the first command if the `chrisbull` marketplace already points at this version):

```sh
claude plugin marketplace add "$PWD"
claude plugin install megapack-hooks@chrisbull
MEGAPACK_HOOKS=all claude
```

**Codex**, from the same root, using the plugin's own local marketplace:

```sh
codex plugin marketplace add "$PWD/plugins/megapack-hooks"
codex plugin add megapack-hooks@megapack-local
MEGAPACK_HOOKS=all codex
```

Check `/hooks` in the host. In Codex review and trust the two definitions individually, then start a new session with the switch. Recheck trust after an update. If your host lacks plugin hooks, filters out the switch, or does not provide an absolute `CLAUDE_PLUGIN_ROOT` (Claude) or `PLUGIN_ROOT` (Codex), use the direct check above. Don't relax permissions to make it work. Native Windows is not supported.

Use `MEGAPACK_HOOKS=start`, `stop` or `all` on the launch command. Any other value or an unset variable skips Python. If you previously exported the variable, run `unset MEGAPACK_HOOKS` and restart the host. To remove even the shell dispatch, disable the plugin in `/plugins` or uninstall it:

```sh
# Claude Code: keep the shared marketplace for other plugins.
claude plugin uninstall megapack-hooks@chrisbull
# Codex: remove only this plugin and its dedicated local marketplace.
codex plugin remove megapack-hooks@megapack-local
codex plugin marketplace remove megapack-local
```

## Limits and tests

The host supplies JSON on stdin, which can include private fields. The handler accepts up to 64 KiB in memory, uses only `hook_event_name`, `source` and `stop_hook_active`, and never echoes or saves the payload. It ignores supplied paths and inspects only fixed file metadata in the process working directory. It runs isolated Python, no project code, external commands, network requests, logs, transcript reads or settings edits. Missing dependencies, malformed or oversized events and I/O errors skip the hint. The handler arms a 500 ms alarm; each adapter requests a two-second host timeout. Output is under 512 bytes.

Run `/usr/bin/python3 -ISB plugins/megapack-hooks/tests/test_hooks.py` from a writable checkout. The suite exercises both shell commands against synthetic inputs in temporary directories and prints per-event timings. On macOS with system Python 3.9.6, ten invocations per adapter/event took about 53–56 ms median in one sample, including shell and interpreter launch. An empty directory yielded 169 bytes at startup and none at stop. These are local fixture timings, not end-to-end host benchmarks. No live plugin install or hook trust is exercised.

## Sources and scope · 0.1.1

0.1.1 checks the absolute plugin path separately from the exact opt-in value. Invalid values such as `disabled:all` no longer launch Python.

Original implementation. Design references only, all MIT:

- [Superpowers 7.0.2](https://github.com/obra/superpowers) — session lifecycle and host JSON envelopes; no full skill injection.
- [gstack 1.110.3.0](https://github.com/garrytan/gstack) — setup diagnostics and stop checks; no transcript inspection or enforcement.
- [ECC 2.2.3](https://github.com/affaan-m/everything-claude-code) — platform-specific registration, package manager hints and bounded startup; no context restoration, automatic summaries, observers or pruning.

This plugin does not replace those broader features. Keep any originals you rely on; no migration or activation changes are automatic.
