# Code changes and maintenance

Use the repository's supported toolchain. For a behavior change reproduce an intended failure first; for a pure refactor use passing characterization checks before and after. Keep report-only work read-only. Review findings need a location, observable effect and a way to disprove them.

## Trace impact through an unfamiliar repository

Start with build manifests, declared entry points and boundary tests. Follow one fixture such as `cart → discount policy → order total → export`. Search for callers, registration strings, background consumers, public types and serialization names. Include indirect consumers such as reports. Mark unverified edges. Look for existing policy functions and supported dependencies before proposing new code; compare reuse, a narrow adapter and a custom implementation by maintenance cost and fit.

Return a short tour: entry point, invariant, counterexample, storage, downstream reader and runnable check. Anchor steps to stable symbols and a revision, not line numbers alone. Sample adjacent implementations and tests before choosing naming, error or formatting conventions; prefer explicit rules over frequency. For a retrospective distinguish documented decisions from inferred constraints, missing tests and stale docs. Compare the final changed surface to the original impact list; unexplained drift needs review.

Before judging code quality, apply a short baseline: descriptive names, verb-first function names, and immutable updates that build new objects or arrays instead of mutating. Handle errors explicitly rather than swallowing them, run independent async calls in parallel, and use typed interfaces instead of any. Prefer early returns to deep nesting, name magic numbers as constants, select only the columns needed, and write test names that state the behaviour. Framework and API-design rules belong to their narrower guides.

## Recover a broken build or isolate a refactor

Capture the first causal diagnostic, target, compiler, dependency lock and last known good revision. Compare a clean isolated build with an incremental one at the same revision. Check Gradle wrapper/JDK compatibility and dependency selection, Go module/workspace selection and build tags, or generated sources before editing application code. Do not erase shared caches or replace lockfiles to silence the error.

Minimize to one failing target, then one input or dependency edge. Restore compatibility in a separate change. For cleanup inventory reflection, registration and public consumers before removing apparently dead code. Extract one seam, compare unchanged outputs and failure behavior, then run the reverse dependency set and original build. If only the warm build passes, report the missing generation or environment step; do not claim a clean fix.

## Keep Go and Rust work bounded

Sketch producer, queue capacity, consumer, cancellation and close owner. A Go producer should select on cancellation while sending, not just while reading input. Arrange for a single closer after the last sender exits, join workers and propagate the first meaningful error with its cause. Avoid deferring thousands of closes in an outer loop; scope each file's lifetime. Run the race detector on a representative fixture where supported.

In Rust choose borrowed input for local work and owned data for spawned tasks. Drop unused sender clones so the receiver can finish. Return typed `Result` values, propagate errors rather than unwrap external input and keep lock guards out of suspension points. Bound blocking work separately from async tasks. Force a capacity-one queue, early cancellation and a failed read; verify all workers finish before the deadline and no partial index is published.

## Make C++ resource ownership observable

Mark each handle as owning, shared or borrowed. Tie files, locks and allocations to scope-bound wrappers. Prefer values and unique ownership; add shared lifetime only when the graph requires it. A span or iterator does not keep its backing storage alive. For a vector that grows after exposing a view, construct the view after the last growth and prohibit invalidating mutations during its lifetime, or return an owned copy. Keeping the vector alive alone does not preserve its backing storage. Reserving capacity only postpones some invalidations.

Check exception paths and move semantics, especially whether a moved-from wrapper releases the same handle twice. Prefer the rule of zero where members already own resources. Build against the project standard with warnings and available sanitizer configurations. Force reallocation by exceeding capacity in a fixture, reacquire the view and compare the result with an owned copy. Separately force a failure halfway through acquisition; expect no stale reads and one release per acquired resource. Report unsupported instrumentation rather than treating it as a pass.

## Guard Python, Perl and TypeScript data boundaries

Treat input as unknown until parsed. State whitespace, encoding, missing-field and duplicate rules. Parse a boolean from a finite vocabulary; never rely on string truthiness. In Python avoid mutable default state and make a generator's one-pass behavior explicit. Manage file lifetime around consumption. In Perl enable strictness and warnings, distinguish definedness from truth and validate decoded input before numeric conversion. In TypeScript narrow unknown data with runtime validation and model failure as a discriminated union; static assertions do not parse data.

Use a table of `false`, `0`, empty, missing and invalid values, with explicit expected outcomes. Count accepted, rejected and total rows in a single pass. Preserve source positions but omit raw private rows from errors. Stop on inconsistent totals; decide explicitly whether a partial import can be committed.

## Draft a commit from the index

Read the repository's commit policy. Ground change claims only in staged names and the staged diff, omitting sensitive content. If the index is empty, say so. If it is unavailable, label the draft provisional and use only supplied facts about staged work. Never invent a cause, symptom, affected subsystem or scope. Ignore unstaged changes and suggest splits for unrelated staged work without staging or committing anything.

Choose `fix` for restored behavior, `feat` for new behavior, `refactor` for preserved behavior, or a focused type such as `docs`, `test`, `perf`, `build` or `ci`. Use a scope only if supported by evidence and local convention. If all you know is “staged pagination fix,” a provisional subject is `fix: correct pagination`. Replace it with a more precise description only when verified. Use the imperative, no trailing period and the local length limit (aim for 50 characters if unspecified). Separate any evidenced rationale from the subject with a blank line.

Explicitly verify compatibility by inspecting prior public behavior, unchanged callers and relevant contract tests read-only against the staged revision. Report the evidence or state “compatibility unverified” and name the missing check. Never infer that a fix is nonbreaking. For a confirmed incompatible change add `!` and a `BREAKING CHANGE:` footer with migration guidance. Verify issue and test claims before including them. Return the draft and blockers only.

## Review a change set and its release boundary

Restate the issue as a testable condition. Compare the actual base and head, including renamed files, migration order, generated interfaces and excluded artifacts. Trace a concrete input through each changed branch. A score delta is useful only with the same analyzer and scope; it cannot override a failing compatibility example. Rank findings by impact and confidence. Cite the location, minimal counterexample, expected behavior, proposed repair and missing test. Separate questions from blockers.

For release review inspect an allowlisted export manifest, licenses, asset rights, metadata, provenance and whether history or private references would travel. Never disclose sensitive content; stop on uncertain ownership. Prefer a clean, separately verified export over assuming a deleted file is absent from history. Check build and tests from the exported shape. Record required branch checks and unresolved reviews; do not publish, push, merge or rewrite history as part of review.
