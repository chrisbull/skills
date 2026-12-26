<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Dead-exports rules

## Dead-exports example: the rules it shows

Condensed from the second worked prompt. Copy the rules, not the words.

### Brief and goal

- Owner's brief: a cli that finds dead exports in a typescript repo, fast, no config, and it must never tell the owner to delete something that is used.
- List the exports nothing uses, with file and line. Dead means no import, re-export or dynamic import anywhere in the repo reaches it. An exported function no file imports is dead, and so is a type no file names. An export only a test imports is not dead, and neither is one a barrel re-exports that something imports. It is not a style linter. It deletes nothing; the owner decides.

### Read first

- TypeScript "Using the Compiler API": build a program, find references, module resolution, and where `paths` aliases go wrong.
- The knip README: what it reports and where it needs config. Credit the idea; copy no text.
- The help text and first output get the care a screen would.

### Rules

- Silence over noise. Report only what is certain; list the rest under "maybe" with the reason. A wrong "dead" costs more than a missed one. Limit: when "maybe" is longer than "dead", the tool is not working.
- The compiler's answer, not a regex's. Resolve imports the way the repo's own `tsconfig.json` does. Limit: dynamic strings such as `import(name)` go under "maybe".
- No config on the first run, not no config ever. It reads `tsconfig.json`; a file can add entry points later.
- Plain output, not a dashboard. One line per finding, `path:line name`, sorted; exit code 1 when anything is dead. Limit: `--json` is a stretch ask.

### Riskiest unknown

It calls a used export dead. The first try answers: does it follow `paths` aliases and barrel files (`export * from`)? Does it count a file used only by a test as used? How many "maybe" lines does a real repo get? If aliases fail, switch to the compiler's own find-references.

### Asks

- `deadx` lists dead exports as `path:line name` and exits 1 when it finds any.
- It runs with no config in a folder with a `tsconfig.json`, and finishes a 2,000-file repo in under 10 seconds.
- Planted case: on a copy of a real repo, add 3 unused exports (a function, a type, a re-export). All 3 are found and nothing else is.
- Control: a small test repo where every export is used through aliases, barrel files and one test. It prints nothing and exits 0.
- Real input: on the 3 test repos, open the first 20 findings in each and mark each right or wrong; give 10 of them to a second model to mark blind. Pass: at most 2 wrong of 60, and the two markings agree on at least 9 of 10.
- Honest limit: help text and README say what it cannot see (dynamic imports, plugins loaded by string, importers outside the repo), and it prints "maybe" for those files.
- A README with install, the one command and real output.
- (stretch) `--json` output.

### Scope

In: `.ts`, `.tsx`, `.js` and `.mjs` in one repo; `paths` aliases; barrel files; type-only exports; test files count as users. Skips `node_modules`, anything `.gitignore` names and generated `.d.ts` files. Needs Node 20 and no dependency but `typescript`. Out: monorepos with several tsconfigs, deleting or fixing anything, editor and CI plugins. `--help` says so.

### Test material

Three of the owner's TypeScript repos, found with `ls ~/Documents/GitHub/*/tsconfig.json`: `shop` (412 files), `blog` (96) and `tools` (230). Read only: copy a repo to a scratch folder before planting anything, and write nothing into the original. Raw findings stay in the scratch folder. Nothing from them ships; anything that ships calls them repo A, B and C.

### Do not

- Delete or rewrite any file the tool reports on.
- Run the audited repo's own scripts, install anything in it or touch its git state. The tool reads files and does nothing else.
- Print a finding that a regex found and the compiler did not confirm.
- Count an export as used because its name is in a comment or a string.
- Ship a test that reads the owner's repos.

### Assumptions

- A file named by `main` or `exports` in `package.json` has importers outside the repo, so its exports go under "maybe", never "dead".
- The tool is for repos with a `tsconfig.json`.

### Must not break

Never call a used export dead. If it does, the owner deletes working code and stops trusting the tool. Kind main-flow, with the planted case and the control as the check, and the real-input run counting wrong findings.

### Properties

- State: the exports found, the references found and the report lines.
- Transitions: scan a file, resolve one import, classify one export.
- Preconditions: classify runs only after every file of the scan was read.
- Postconditions: every reported export has no reference in the scanned files.
- Invariants: an export with any reference is never reported dead, and the same input gives the same report.
- Liveness: a scan ends within the size cap on any folder, under a disk that answers every read.

### Moment and judge focus

- Moment: the first run on a repo the owner knows well. The list is short and every line is right.
- Judge focus: can you make it call a used export dead (aliases, barrels, type-only imports, a file used only by a test); how many "maybe" lines does a real repo get, useful or noise; what does the first run print with and without a `tsconfig.json`; is the help text honest about what it cannot see; how long does the largest repo take.
