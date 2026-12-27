# Checking safety, access and accuracy

Work on systems you are allowed to test, with invented data. Report what was not checked as plainly as what was.

## Guard inputs that choose an address, a path or a package

Threat model first. Map the trust boundaries (requests, form fields, uploads, webhooks, queues, third-party responses, model output), name the assets (credentials, personal data, payments, admin actions, money movement), run a STRIDE pass over each boundary (spoofing, tampering, repudiation, information disclosure, denial of service, privilege elevation), and write an abuse case beside each use case. The first test is the abuse case. A feature whose boundaries cannot be named is not ready to secure.

Treat every external input as hostile. Trust follows who could have **written** the value, not where you read it. That includes process arguments, environment values, file names, job payloads and model output, not only web requests. Three cases are easy to miss:

**An address your server will fetch** (webhook, import from link, preview). Allow only the schemes and, where you can, the hosts the feature needs. Resolve every DNS record for the name, and refuse if any result is loopback, private, link-local, reserved or the cloud metadata address, for IPv4 and IPv6. Connect to the address you checked, pinning it, because a second lookup can differ. Forbid redirects, or repeat every check for each one. Note the DNS-rebinding gap that remains. Limit time and size, and send no internal credentials. Fixture cases: `http://127.0.0.1`, `http://[::1]`, `http://169.254.169.254`, a public name resolving to a private address, and a redirect to one. Each must be refused before any connection, tested with a fake resolver, not a live target.

**A path you will delete, move or overwrite.** Resolve links first. Then require all three: the path is inside a fixed parent folder, it is not that folder itself, and something recorded earlier shows this job created it. An empty variable, `..`, a link leading outside, and a sibling whose name merely starts the same (`/data/app-old` for `/data/app`) must all be refused. On refusal, stop and log it. Never fall back to a wider path.

**A package you will install.** Find the installation boundary and package manager from the lockfile, the `packageManager` field and CI. Stop on competing lockfiles, and pin the manager version. Read a new package's exact name, owner, maintenance, age, source link and install script before anything runs. Install with scripts blocked, approve the minimum that is needed and reviewed, and verify with a frozen, immutable install. Check registry signatures, and treat absent provenance as a finding. Review the transitive graph, not only the top package. For each audit finding, ask whether the vulnerable code is reachable at run time, in the build or in deployment, and whether a fix exists. Never apply a forced fix unread, because it can cross a major version. Record each delay with its reason and a review date. A clean audit covers only known problems, not a new malicious or look-alike package.

**Sort the rules into three tiers.** **Always:** validate external input at the boundary with a schema and reject invalid input with a 422 and structured details, so downstream code uses only parsed, typed values; parameterize every database query and never concatenate user input into SQL; rely on the framework's output encoding, and sanitize raw HTML with an allowlist sanitizer if unavoidable; use HTTPS for all external communication; hash passwords with bcrypt (at least 12 rounds), scrypt or argon2; take the session secret from the environment; set session cookies `httpOnly`, `secure` and `sameSite` lax or strict with a bounded `maxAge`, since `sameSite` is the CSRF defense and `none` sends cookies cross-site; set security headers on every response (CSP starting from `default-src 'self'`, HSTS, `X-Frame-Options`, `X-Content-Type-Options`); run the audit against the committed lockfile before a release. **Ask first:** new authentication flows, new kinds of personal or payment data, new outside services, CORS changes, file upload handlers, rate-limit changes, and granting roles. **Never:** commit secrets, log passwords, tokens or card numbers, treat client-side checks as a boundary, disable security headers for convenience, pass user data to `eval` or `innerHTML`, keep auth tokens in `localStorage`, or show stack traces to users.

For personal data, write per field: why it is needed, who receives it, when it is deleted, and every copy, including caches, search indexes, analytics and backups. Gate collection and third-party sharing on consent. Support export, correction and deletion, and test each on an invented person. With no reason, do not collect it.

Hardening specifics: check authorization on each request for the specific resource, not only that someone is signed in. Restrict CORS to an explicit origin list from configuration, never `*` with credentials. Strip password hashes and reset tokens before any response, and return generic errors. Validate uploads by allowlisted type, a size cap and magic bytes, since the extension proves nothing. Limit auth endpoints to about 10 attempts per 15 minutes, in a store shared by all instances, because in-memory counters multiply by instance count.

Language-model features add rules. Model output is untrusted: never pass it to `eval`, SQL, a shell, `innerHTML` or a file path; parse it, validate it against a schema, then encode it. Untrusted text (a user message, a fetched page, a PDF) can carry instructions, and the system prompt is not a security boundary, so enforce permissions in code. Keep secrets, other tenants' data and the full system prompt out of context. Scope tool permissions, check every tool argument, and confirm destructive actions. Cap tokens, request rate and recursion depth, validate documents before indexing, and partition retrieval indexes per tenant.

**Rationalizations to reject:** "it's an internal tool", "we'll add security later", "the framework handles it", "it's only a prototype". Each one is a reason to check, not to skip.

**Return:** `input | who can write it | check | refused cases tried | result | gap`.

**Red-flag scan before sign-off:** unauthenticated endpoints, wildcard CORS, stack traces, an in-memory limiter across instances, `eval` or `innerHTML` on untrusted data, and secrets in history. Then walk the security checklist in the security guide, which is the reference for implementation patterns: authentication, authorization, input, data protection, headers and CORS, dependencies, language-model features and error handling. Confirm the audit is clean and that headers are present.

## Audit a finished page and name what was not tested

Fix the scope first: which pages, which states (empty, error, open dialog, signed in), the target level (usually WCAG 2.2 AA), and which browser, screen reader and zoom level are actually available here.

1. **Run an automatic checker on every state**, not only the first view. Run axe-core and pa11y, both at pinned versions, through one combined script. Save the JSON report and record each tool version. Treat a crash or a page that did not load as "not checked", never as zero problems. Confirm each finding on the element.
2. **Triage by severity**: critical, serious, moderate or minor. Then rank by the blocked task, not the tool's label: someone cannot finish, someone finishes with real difficulty, or it is a small annoyance.
3. **Use only the keyboard.** Do the main task from start to end. Focus is always visible and never hidden under a fixed bar, the order matches the visual order, a dialog keeps focus and returns it on close, and nothing traps you.
4. **Listen with a screen reader.** Navigate by heading, landmark, link and rotor. Check form labels, that each control announces its name, role and state, that errors are announced when they happen, and that dynamic updates are announced once. Without an available reader, inspect the accessibility tree and record that pair as **manual/untested**, never as verified.
5. **Change how it looks.** Text at 200% without content loss; a page 320 CSS pixels wide without sideways scrolling; forced colors and high-contrast mode; reduced motion. Contrast is at least 4.5:1 for text, and 3:1 for large text and for the parts of a control needed to recognize it. Touch targets are at least 24 by 24 CSS pixels or have enough spacing (SC 2.5.8); 44 by 44 is the AAA note. Meaning never depends on colour alone.

Start from the baseline checklist: alt text, labels, keyboard access, visible focus, contrast, headings, language and error messages. Repair the cause in the shared component, then check its other uses. Use a real button, label or heading before adding ARIA, since wrong ARIA is worse than none. Repeat the check that found the problem, by the same method.

Before completing, confirm: no critical or serious violations, every form field labelled, images have alt text, focus order matches the visual order, and each screen-reader and keyboard result is recorded as passed, failed or not tested.

**Report:** `page and state | who is blocked, from what | rule | evidence | repair | rechecked how`, then a table of each method and environment marked *passed*, *failed* or *not tested*. An automatic pass finds only some problems, so never call it conformance. Changed UI also needs the pixel-audit gate. This guide audits finished UI; build new UI with the frontend guide (`megapack-frontend`) first.

## Find documents the code has left behind

A page can sound certain and be wrong. Let history point to the pages worth reading, then let the code decide.

1. Pair each document with the code it describes, from its links, names and examples. Start with what costs most when wrong: setup, commands, public interfaces, limits and recovery steps.
2. List the commits that touched the code after the document last changed:

```sh
doc=docs/limits.md code=src/limits
last=$(git log -1 --format=%H -- "$doc")
if [ "$(git rev-parse --is-shallow-repository)" = true ]; then echo "can't tell: history is cut short"
elif [ -z "$last" ]; then echo "can't tell: $doc has no commits here"
elif [ -z "$(git ls-files -- "$code")" ]; then echo "can't tell: nothing tracked at $code"
else git log --oneline "$last..HEAD" -- "$code"; git status --short -- "$doc" "$code"
fi
```

3. Read each listed change and ask whether a sentence, number, command or example is now false. A list is a reason to look, not proof: a rename may alter nothing. An empty list is not proof either. Someone may have fixed only a typo in the page since, or the behavior may live in another folder.
4. Check the claims themselves. Run safe commands in a scratch copy, compare defaults and limits with the source, and open the links.
5. Correct the page in its own voice. Keep every number, condition and caveat that is still true, and do not add promises the code does not make. In a dated log or decision record, add a new entry; never rewrite an old one.

**Return:** `document | claim | what the code does now, with location | stale, correct or can't tell | repair`. "Can't tell" is a valid result, so never fold it into "correct".

To stop it recurring, keep the fact in one place and generate or link the rest, or make a test run the documented example. A reminder that fires on every code change is soon ignored.

**Write a decision record for anything expensive to reverse:** a framework, a database, an authentication strategy, an API style, a host. Use the repository's existing folder, numbering and format if it has one. Otherwise give each record a title, a status (proposed, accepted, superseded or deprecated), a date, the context, the decision, the alternatives with why each was rejected, and the consequences, including what the choice makes harder. Never delete an old record; supersede it with a new one that links back.

**Comment the why, not the what.** Comment a non-obvious constraint or a known gotcha, next to the code it affects. Do not restate obvious code, leave TODOs for work you can just do, or keep commented-out code, since git holds it.

**Document public interfaces where the types live.** Give each public function its parameters, return value, errors and one example in its type comments. For a REST API, keep the OpenAPI description current.

**Keep the README to what a newcomer needs:** a paragraph on what the project does, quick start, a commands table, a short architecture overview that links to the decision records, and how to contribute.

**Keep the changelog for users.** Newest entry first, grouped as Added, Changed, Fixed, Deprecated, Removed and Security. Each entry says what changed for the user and links the issue. Do not rewrite older entries; add a new one.

**Keep the rules files and specs current for agents.** A stale rules file makes agents re-decide settled questions and walk into known traps.

**Review the prose last.** Mark the names, numbers, units, commands, paths, links, conditions and trade-offs that must survive. Cut stock introductions and promotional words. Never replace a caveat with a stronger promise. Run the examples as written and restore any qualifier the edit dropped.
