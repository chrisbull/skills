# Finding calibration

## Which findings survive a second read?

- Trace one reachable input. If a guard rules it out, withdraw the finding. If the guard lives in only one caller, identify the unguarded caller precisely.
- Compare before and after on that input. If behavior predates the patch, separate existing debt from a newly introduced blocker.
- Estimate impact and likelihood independently. A rare irreversible loss can block release. A repeated convenience cost may be worth fixing without blocking. State what evidence could change severity.

## Worked comment

“`cache.ts:38` now stores the localized title under only the article ID. Open French, then English for the same article: the second read returns the French title until expiry. Include locale in the key or cache the untranslated record. Exercise both read orders against the same cache.”

This identifies a defect without claiming the example was executed. For retired readers, enumerate durable files, delayed jobs and downstream clients; absence of current writers says nothing about those inputs. Resolve a disputed removal with a versioned fixture and an explicit support cutoff.

## Responding to a disputed review

Sort comments into demonstrable defects, unclear claims and preferences. Resolve ambiguous scope before implementing dependent requests. For a valid correction cite the change and check that proves it. For a disputed request, show the smallest counterexample from the supported contract and offer a narrower alternative. If a reviewer’s suggestion and the acceptance criteria disagree, surface that conflict rather than silently treating either as a new requirement. Recheck resolved threads against the final revision.

Local comparison points (names only, not dependencies): code-review-and-quality, receiving-code-review, code-review.
