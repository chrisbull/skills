# Checking safety, access and accuracy

Work on systems you are allowed to test, with invented data. Report what was not checked as plainly as what was.

## Guard inputs that choose an address, a path or a package

These three are easy to miss, because the value looks like ordinary data. Trust depends on who could have **written** it, not on where you read it. A file name, a queue message, another program's arguments and a model's answer can all be written by someone else.

**An address your server will fetch** (webhook, import from link, preview). Allow only the schemes and, where you can, the hosts the feature needs. Look up the name, and refuse if any result is loopback, private, link-local, reserved or the cloud metadata address, for IPv4 and IPv6. Then connect to the address you checked; a second lookup can give a different one. Turn redirects off, or repeat every check for each one. Limit time and size, and send no internal credentials. Fixture cases: `http://127.0.0.1`, `http://[::1]`, `http://169.254.169.254`, a public name that resolves to a private address, and a redirect to one. Each must be refused before any connection. Use a fake resolver, not a live target.

**A path you will delete, move or overwrite.** Resolve links first. Then require all three: it is inside a fixed parent folder, it is not that folder itself, and something recorded earlier shows this job created it. An empty variable, `..`, a link leading outside and a sibling whose name merely starts the same (`/data/app-old` for `/data/app`) must all be refused. On refusal, stop and log it. Never fall back to a wider path.

**A package you will install.** Find the one lockfile and package manager that own the folder; if two disagree, stop. Read a new package's exact name, owner, age, source link and install script before anything runs. Install with scripts off, then allow only those that are needed and reviewed. For each audit finding, ask whether the vulnerable code can be reached at run time, in the build or in deployment, and whether a fix exists. Never apply a forced fix unread, because it can cross a major version. Write down each delay with its reason and a review date. A clean audit covers only known problems, not a new malicious or look-alike package.

If a secret reached a shared remote, treat it as known to others. The owner replaces it first; cleaning history comes second.

For personal data, write per field: why it is needed, who receives it, when it is deleted, and every copy, including caches, search indexes, analytics and backups. With no reason, do not collect it. Test deletion and export on an invented person, and check each copy.

**Return:** `input | who can write it | check | refused cases tried | result | gap`. For roles and tenants, use the access table in the security guide.

## Audit a finished page and name what was not tested

Fix the scope first: pages, states (empty, error, open dialog, signed in), the target level, usually WCAG 2.2 AA, and which browser, screen reader and zoom are really available.

1. **Run an automatic checker on every state**, not only the first view. Use the one the project has. Save the full report and the tool version. Treat a crash or a page that did not load as "not checked", never as zero problems. Confirm each finding on the element.
2. **Use only the keyboard.** Do the main task from start to end. Focus is always visible and never hidden under a fixed bar, the order makes sense, a dialog keeps focus and returns it on closing, and nothing traps you.
3. **Listen with a screen reader.** Move by heading, by landmark and by control. Each control says its name, role and state. Errors and updates are announced once, when they happen. Without one, inspect the accessibility tree and mark speech as **not tested**.
4. **Change how it looks.** Text at 200%, a page 320 CSS pixels wide without sideways scrolling, high-contrast mode and reduced motion. Contrast is at least 4.5:1 for text, and 3:1 for large text and for the parts of a control needed to recognize it. Targets are at least 24 by 24 CSS pixels, or have enough space around them. Meaning never depends on color alone.
5. **Rank by blocked task**, not by the tool's label: someone cannot finish, someone finishes with real difficulty, or a small annoyance.

Repair the cause in the shared component, and look for its other uses. Use a real button, label or heading before adding ARIA, since wrong ARIA is worse than none. Then repeat the check that found the problem, by the same method.

**Report:** `page and state | who is blocked, from what | rule | evidence | repair | rechecked how`. Follow it with a table of each method and environment as *passed*, *failed* or *not tested*. An automatic pass finds only some problems, so never call it conformance. Changed UI also needs the pixel-audit gate.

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
