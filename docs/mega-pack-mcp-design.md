# Mega Pack's own MCP server: design

**Status:** built, and shipped in Mega Pack 0.9.0. The live check in step 5 is still to do. The rest of this page is the design as written before the build, corrected where the build differed. A throwaway prototype checked the claims marked **P**, then was deleted.

**Goal:** Mega Pack ships its own small MCP server and never depends on one from oh-my-claudecode (OMC), ECC, gstack or Superpowers.

## Summary

- **Mega Pack already depends on none of them.** No guide, command or agent calls an MCP tool. All 24 guides run a bundled Python script, `runtime/pack.py`, through Bash.
- **So this server adds convenience, not independence.** It gives agents without Bash a way to read a diff and look up procedures, and replaces a Python command with one narrow permission.
- **Version one has four read-only tools:** `playbook_search`, `playbook_read`, `route` and `review_diff`. OMC's server has 50.
- **No packages, no network, no writes.** Node built-ins only, over stdio.
- **The command-line route stays.** Guides linked by Skillshare, and Codex, don't get a plugin's server.

## What the originals provide

From the MCP settings, plugin manifests and server code in the installed copies (OMC 5.8.6 and 5.8.10, ECC 2.2.3). The tool lists of `t`, `team`, `context-mode` and `antislop-contrast` come from starting each server in an empty folder. "Calls it" means one of our guides, commands or agents does.

| Server | From | Tools | Needs | Mega Pack calls it |
| --- | --- | --- | --- | --- |
| `t` | OMC | 50, listed below | Node, plus `ast-grep`, language servers and Python for some tools; writes to `.omc/` | No |
| `team` | OMC, retired | 4. Three only say to use the `omc` command; the fourth cleans up | Node, `omc` command | No |
| `chrome-devtools` | ECC, its only default | Browser control and performance; not listed here because it must be downloaded | `npx` download, Chrome | No |
| `ecc-memory-vault` | ECC, optional | `memory_save`, `memory_search`, `memory_read`, `memory_doctor` | Node and the `ajv` package; exits at start without it | No |
| 36 others | ECC's optional list | Third-party: GitHub, Jira, Supabase, Vercel, Cloudflare, Exa, Context7, Playwright and more | Mostly an account, key or download | No |
| `gbrain` | gstack, optional setup | Not listed here because it is a separate install. gstack's files name 15, such as `search`, `put_page`, `takes_add` and `code_search` | A separate program, a local or Supabase database, and an optional key for embeddings | No |
| None | Superpowers | Its Muse manifest has an empty server list. The brainstorming preview is a plain web page | | |
| None | feature-dev, frontend-design, claude-md-management | | | |

gstack also drives the browser with its own command-line tool, not MCP. Its docs give the reason: every MCP call adds schema text to the context.

Other scanned sources that ship or configure a server:

| Server | From | Tools | Needs |
| --- | --- | --- | --- |
| `context-mode` | context-mode | 9: run code, batch, index, search, resume, stats, doctor, upgrade, purge | Node, local store. Elastic License 2.0, so don't copy it |
| `antislop-contrast` | anti-slop | `check_contrast`: ratio and WCAG verdict for two colours | Python |
| `mempalace` | MemPalace | Shared memory | Its own program |
| `paperclip` | Paperclip | Controls a running Paperclip | That local server |
| `context7`, `prompts.chat` | Same names | Library docs; prompt registry | Hosted services; Context7 takes a key |
| `playwright`, `chrome-devtools`, `shadcn` | ui-ux-pro-max | Browser and component registry | `npx` downloads |

### OMC's 50 tools

24 are named in at least one OMC skill, agent or command. The other 26 are not.

| Group | Tools | Purpose | Decision |
| --- | --- | --- | --- |
| Code intelligence (12) | `lsp_hover`, `lsp_goto_definition`, `lsp_find_references`, `lsp_document_symbols`, `lsp_workspace_symbols`, `lsp_diagnostics`, `lsp_diagnostics_directory`, `lsp_servers`, `lsp_prepare_rename`, `lsp_rename`, `lsp_code_actions`, `lsp_code_action_resolve` | Symbols, errors, renames | Drop. Claude Code runs language servers itself through plugins |
| Code patterns (2) | `ast_grep_search`, `ast_grep_replace` | Search and replace by syntax | Drop. Needs a native package; no guide asks for it |
| Python (1) | `python_repl` | Run Python and keep its state | Drop. Runs any code; Bash covers it |
| Loop state (6) | `state_read`, `state_write`, `state_clear`, `state_list_active`, `state_get_status`, `state_migrate_non_git` | Remember where a loop is | Drop. Loops belong to `projects-task-router` |
| Notes and memory (15) | `notepad_*` (6), `project_memory_*` (4), `shared_memory_*` (5) | Save facts and hand them over | Drop. A second memory store is deferred |
| Wiki (7) | `wiki_ingest`, `wiki_query`, `wiki_lint`, `wiki_add`, `wiki_list`, `wiki_read`, `wiki_delete` | Project wiki pages | Drop. Only OMC's `wiki` skill uses it |
| History (3) | `trace_timeline`, `trace_summary`, `session_search` | Replay hooks, search old sessions | Drop. Needs OMC's hooks or private transcripts |
| OMC upkeep (4) | `deepinit_manifest`, `load_omc_skills_local`, `load_omc_skills_global`, `list_omc_skills` | Serve OMC's own files | Drop |

**Two lessons from it:**

- **Commit runnable source.** OMC builds its server into `bridge/`, which Git ignores. A copy taken from Git registers a server whose file does not exist. Ours has no build step.
- **Keep it small.** OMC's tool definitions are 31 KB. Four tools take 2.4 KB (**P**).

## The tools we need

| Tool | Arguments | Who needs it | Why it earns a place |
| --- | --- | --- | --- |
| `playbook_search` | `topic`, optional `domain` | 22 domain guides and the router | Each tells Claude to find its real folder behind a link, then run Python there. The server knows its own folder |
| `playbook_read` | `id` | All 24 guides | Second half of the same lookup |
| `route` | `objective`, optional `context` | `megapack-router` | Its first step |
| `review_diff` | optional `base`, `dir`, `paths` | `review-pr` and `feature-dev` | Three of the six `review-pr` agents, and the one `feature-dev` starts three times, have no Bash. So both commands paste the whole diff into every prompt |

`review_diff` is the only one that does something new. The typical commit here (median of the last 20) is a 5 KB diff, so pasting it for six agents means writing about 7,000 tokens. The Superpowers branch is 62 KB, which makes it about 94,000.

**Left out on purpose:**

| Candidate | Reason |
| --- | --- |
| `doctor` | It must work when the server is broken, so it stays a command. `--repair` also writes files |
| `sources` | Returns private local paths from an optional catalog |
| `discover`, `benchmark` | Maintenance only |
| Contrast check | Useful to `a11y-architect`, which has no Bash, but no guide depends on it. First candidate for version two; write our own |
| Browser, docs lookup, web search, tickets | Need a download, an account or a hosted service. Use what the host has |
| Memory or state | Needs its own decision |

## Design

### Layout

```text
plugins/mega-pack/
├── .claude-plugin/plugin.json   gains "mcpServers"
├── mcp/server.js                stdio loop and both protocol versions
├── mcp/tools.js                 four definitions, argument checks, handlers
├── mcp/run.js                   the only file that starts a program
└── tests/mcp.test.js            picked up by the existing test command
```

### Runtime

- **Node 18+, CommonJS, built-ins only,** like the guards. No MCP SDK: Claude Code [installs npm packages](https://code.claude.com/docs/en/plugins/loading#node-js-package-dependencies) only for a plugin it copies from a marketplace. One loaded in place, with `--plugin-dir` or from a local marketplace, would start without them.
- **`pack.py` stays the only lookup code.** The server runs it with fixed arguments and returns its JSON unchanged. A lookup takes about 35 ms (**P**).
- **It needs both Node and Python 3.9+.** The guides already need Python, and only the guards need Node.
- **Cost:** one Node process per session, about 41 MB (**P**).

**Alternative: write it in Python.** That needs one runtime instead of two and no second process per lookup. Node is used here because the brief prefers it. Nothing else in this design changes.

### Protocol

Support both, as the [specification](https://modelcontextprotocol.io/specification/2026-07-28/basic/versioning) allows. Both worked (**P**).

- **Current (`2026-07-28`):** no handshake. Answer `server/discover`; read the version from each request's `_meta`; put `resultType` in every result, and `ttlMs` and `cacheScope` in `server/discover` and `tools/list`. Reject other versions with error `-32022` and the supported list.
- **Older (`2025-11-25` and before):** answer `initialize` and `ping`.
- **Claude Code** has used the current version since 2.1.323 and falls back to the older handshake.
- Bad arguments return a normal result with `isError: true`, so Claude can correct them. An unknown tool is a protocol error.
- Only protocol messages go to stdout. Exit when stdin closes.

### Registration

```json
"mcpServers": {
  "pack": { "command": "node", "args": ["${CLAUDE_PLUGIN_ROOT}/mcp/server.js"] }
}
```

- **Inline, not in a root `.mcp.json`.** Claude Code would also read that file as project settings for anyone who opens this folder.
- **Full tool names** look like `mcp__plugin_mega-pack_pack__playbook_search`.
- **On by default with the plugin.** It cannot change or block anything, unlike the guards. Turn it off in `/mcp`.
- **Little context cost.** Claude Code loads only tool names and the server's short instructions until a tool is needed.
- `claude plugin validate --strict` passes, and `claude --plugin-dir <plugin> mcp list` shows the server (**P**).

### How guides, commands and agents change

- **23 guides:** "If `playbook_search` is listed, use it, then `playbook_read`. Otherwise run the command below." `megapack-router` also gets `route`. `megapack-doctor` stays as it is.
- **`review-pr` and `feature-dev`:** pass `base` and `dir` to the agents instead of the diff when the reviewed branch is checked out. Keep pasting for any other pull request, because fetching it needs the network.
- **`code-reviewer`, `comment-analyzer`, `type-design-analyzer`:** add `review_diff` to `tools:`. The last two are credited as unchanged, so `CREDITS.md` and their header comments change too.

### How `review_diff` works

1. **Find the repository.** `dir` defaults to `CLAUDE_PROJECT_DIR`, usually the folder the session started in. It does not follow a session into a worktree or a nested repository, so commands must pass `dir`. Allow a repository inside the project, or a worktree Git lists for it. Nothing else.
2. **Compare** the merge base of `base` and `HEAD` with the files on disk. `base` defaults to `origin/HEAD`, then `main`.
3. **Return** folder, branch, commit, base, merge base, changed files with line counts, names of untracked files, names of withheld files, and the diff. An agent can then see if it has the wrong snapshot.
4. **Limit** the diff to 40,000 characters; Claude Code moves results over 50,000 to a file. Over the limit, return only the file list and ask for `paths`. Cut a single larger file and say so.

## Security limits

The server runs as the user, so these are limits on our code, not a sandbox.

| Limit | How |
| --- | --- |
| No network | No network module. `GIT_NO_LAZY_FETCH=1`: without it, a diff in a partial clone downloaded a missing file (**P**) |
| No writes | No file writing. `GIT_OPTIONAL_LOCKS=0` is not enough: `git diff` can still save new file times to the index. The build also sets `diff.autoRefreshIndex=false`, and together they leave the index unchanged |
| Only two programs | `python3` and `git`, with fixed options and no shell. 10-second limit, 4 MB of output, at most four at once |
| No secrets passed on | Child programs get only `PATH`, `HOME`, a language setting and the Git switches |
| Stay in the project | Compare real paths. A link out, an outside folder and a repository whose settings point elsewhere were all refused (**P**) |
| No secret files | Leave out `.env*`, keys, `.npmrc`, `.netrc` and similar, and name what was withheld. A secret in an ordinary file still shows |
| No programs named by the repository | See below |
| Strict input | Reject unknown arguments, wrong lengths, `..` and absolute paths in `paths`, a leading dash in `base`, and lines over 1 MB. Pass free text after `--` |
| Treat text as data | Say so in every diff result |

**A repository can name programs that `git diff` runs.** The prototype found one gap after the usual flags:

- `--no-ext-diff`, `--no-textconv` and `core.fsmonitor=false` stopped three kinds.
- **Clean filters still ran.** List every `filter.*` setting and blank it for the call.
- **Blank them with `GIT_CONFIG_COUNT`, `GIT_CONFIG_KEY_n` and `GIT_CONFIG_VALUE_n`, not `-c`.** With `-c`, a filter named `a=b` still ran.
- Add `--ignore-submodules=dirty` and `--submodule=short`, because a submodule has settings of its own. Any other `--submodule` style starts a second Git inside the submodule, which uses those settings.
- Side effect: a changed Git LFS file shows its contents, not its pointer.

## Testing without a live session

`node --test plugins/mega-pack/tests/*.test.js` starts the real server, writes JSON lines to it and reads the replies.

1. **Protocol:** both versions, unsupported version, unknown method, broken JSON, oversized line, exit when stdin closes.
2. **Tool list:** four names in a fixed order, all marked read-only, under 4 KB.
3. **Same answers as `pack.py`** for search, read and route, including switched-off collections.
4. **Bad input:** every row under "Strict input".
5. **`review_diff`:** committed, uncommitted and untracked changes; worktree; nested repository; no commits; detached `HEAD`; too large; withheld files.
6. **Hostile repository:** each program type above writes a marker file if it runs. Include a filter named `a=b` and a partial clone. Expect no marker, the same missing objects and an unchanged index.
7. **Limits:** run under `node --permission --allow-fs-read='*' --allow-child-process`. On Node 26 that refused writes and network calls (**P**); skip it where Node lacks the flag. It does not limit `git` or `python3`; test 6 covers Git.
8. **Clean environment:** a fake `git` prints what it received; a planted token must not be there.
9. **Packaging:** the registered file exists, and every tool name in an agent, command or guide is real.

Then `claude plugin validate --strict plugins/mega-pack` and `scripts/check.sh`.

**One live check stays:** in a real session, call each tool once and run `review-pr` on a small local branch.

## Build order and effort

| Step | Work |
| --- | --- |
| 1 | `server.js`, `run.js`, the three lookup tools, tests 1 to 4 and 7 to 9 |
| 2 | `review_diff` and tests 5 and 6 |
| 3 | Guide, command and agent edits; credits |
| 4 | `README.md`, `OPERATIONS.md`, `CHANGELOG.md`, the layout list in `AGENTS.md`; version bump |
| 5 | Review, then the live check |

**Estimate: about a quarter of a working day** if an agent builds it, including tests and one outside review. The live check is extra. Step 2 carries most of the risk; steps 1, 3 and 4 also work without it.

Build after the Superpowers batch merges. It takes version 0.5.0 and edits the same README and changelog.

## Decisions needed

1. **Build it now?** Independence does not depend on it. `review_diff` is the best reason to.
2. **Node or Python?** Node as briefed, or Python for one runtime fewer.

## Not verified

- No live session called the server. Whether a plugin agent receives a plugin's MCP tool through `tools:` is documented in parts, not tested.
- Whether Claude picks these tools over the command, and how often each call asks for permission.
- The tools of `chrome-devtools`, `gbrain`, MemPalace, Paperclip, ECC's optional servers and the hosted ones. They were not started or downloaded. `ecc-memory-vault` was read, not run.
- Which Git versions ignore `GIT_NO_LAZY_FETCH`. Refuse partial clones on those.
- Token figures are bytes divided by four.
- Windows. The prototype ran on macOS with Node 26, Python 3.15 and Git 2.54.
