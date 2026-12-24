---
# Changed from affaan-m/ECC@4adeee6 (MIT). See CREDITS.md.
description: Safely identify and remove dead code with verification after each change.
disable-model-invocation: true
---

# Refactor Clean

Safely identify and remove dead code with test verification at every step.

## Step 1: Detect Dead Code

Run analysis tools based on project type. Use only tools that are already installed: `npx --no-install` stops `npx` from downloading one. If a useful tool is missing, ask before installing or downloading it.

| Tool | What It Finds | Command |
|------|--------------|---------|
| knip | Unused exports, files, dependencies | `npx --no-install knip` |
| depcheck | Unused npm dependencies | `npx --no-install depcheck` |
| ts-prune | Unused TypeScript exports | `npx --no-install ts-prune` |
| vulture | Unused Python code | `vulture src/` |
| deadcode | Unused Go code | `deadcode ./...` |
| cargo-udeps | Unused Rust dependencies | `cargo +nightly udeps` |

If no tool is available or approved, use Grep to find exports with zero imports:
```
# Find exports, then check if they're imported anywhere
```

## Step 2: Categorize Findings

Sort findings into safety tiers:

| Tier | Examples | Action |
|------|----------|--------|
| **SAFE** | Unused utilities, test helpers, internal functions | Delete with confidence |
| **CAUTION** | Components, API routes, middleware | Verify no dynamic imports or external consumers |
| **DANGER** | Config files, entry points, type definitions | Investigate before touching |

## Step 3: Safe Deletion Loop

For each SAFE item:

1. **Run full test suite** — Establish baseline (all green)
2. **Check each file you will touch** — It is clean if Git tracks it (`git ls-files --error-unmatch -- <file>` succeeds) and `git status --porcelain -- <file>` prints nothing. If it isn't clean, it may hold the user's own uncommitted work
3. **Delete the dead code** — Use Edit tool for surgical removal, and keep the exact text you removed. Delete a whole file only if it was clean in step 2; otherwise skip it and report it
4. **Re-run test suite** — Verify nothing broke
5. **If tests fail** — Immediately undo only this deletion and skip this item. Put the removed text back with Edit. To bring back a whole file that was clean in step 2, use `git restore -- <file>`. Never restore a file that wasn't clean, or one that holds an earlier deletion you are keeping: that would discard those changes too
6. **If tests pass** — Move to next item

## Step 4: Handle CAUTION Items

Before deleting CAUTION items:
- Search for dynamic imports: `import()`, `require()`, `__import__`
- Search for string references: route names, component names in configs
- Check if exported from a public package API
- Verify no external consumers (check dependents if published)

## Step 5: Consolidate Duplicates

After removing dead code, look for:
- Near-duplicate functions (>80% similar) — merge into one
- Redundant type definitions — consolidate
- Wrapper functions that add no value — inline them
- Re-exports that serve no purpose — remove indirection

## Step 6: Summary

Report results:

```
Dead Code Cleanup
──────────────────────────────
Deleted:   12 unused functions
           3 unused files
           5 unused dependencies
Skipped:   2 items (tests failed)
Saved:     ~450 lines removed
──────────────────────────────
All tests passing PASS:
```

## Rules

- **Never delete without running tests first**
- **One deletion at a time** — Atomic changes make rollback easy
- **Skip if uncertain** — Better to keep dead code than break production
- **Don't refactor while cleaning** — Separate concerns (clean first, refactor later)
