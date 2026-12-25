# Seeing and steering what is live

Designing signals, alerts and switches is planning work. Turning them on, changing thresholds or moving traffic in a live system needs its own approval.

## Instrument a feature from the questions it must answer

Write the two to four questions someone will ask when this feature misbehaves, before adding any signal. For a nightly statement run: did every account get one, which step failed for those that did not, and is the bank feed slower than last week? A signal that answers none of them is cost and noise. A question with no signal is the gap to close.

| Need | Signal | Watch for |
| --- | --- | --- |
| How often, how slow, how full | Metric | Every label value makes a new series. Use the route template, outcome class or provider, never an ID, raw URL or message |
| Which hop used the time | Trace | It breaks at a queue or job unless the context travels in the message |
| What happened to this one item | Structured event | Volume grows with traffic. Give it a fixed event name and an allowlist of fields |

1. Start a run ID where work enters, or accept one from a trusted caller. Carry it through calls, queue messages and child jobs. Record beside it **what started the run** (schedule, replay, person at a terminal), because the ID alone cannot say.
2. For each endpoint and each outside service, count requests and failures and keep a duration histogram. For each pool, queue or disk, record how full it is, how much is waiting and its errors. Read p50, p95 and p99; a mean hides the slow tail.
3. Give each level one meaning: `error` needs a person, `warn` was handled but should not become common, `info` is a business event, `debug` is off in production. A retry that worked is not an error.
4. Keep credentials, request bodies and personal details out of every signal, including the error path and the fallback logger.

**Alerts.** Wake someone only for harm a user would notice, such as failed payments or statements more than an hour late. High CPU belongs on a dashboard. Each alert needs a threshold with a reason, a duration, an owner and a link to a short runbook: *what this means, the first thing to look at, how to stop the harm, who to call next*. Use two levels, now and this week. Delete an alert whose usual answer is "ignore it". After each incident, fix the runbook step that was wrong.

If there is a reliability target, agree beforehand what a spent error budget changes. For example, below a fifth left, ship only low-risk changes; at zero, ship only repairs.

**Prove it.** In a test environment, cause one failure of each kind. Find it from the signals alone, without opening the source, then follow its run ID from end to end. Trip every new alert once and check who received it. List the questions you still cannot answer.

## Give a feature flag an owner and an end date

A flag separates putting code live from letting people use it. It also doubles the paths to test, so it needs an exit from the first day. Record it before the first use:

`name | what it guards | owner | default if the flag service is down | who sees it now | next step and its evidence | remove by`

1. Release with the flag off, and confirm nothing changed for users. Test both positions in the normal test run. If two flags can meet, test the combinations that can really occur, or make one wait for the other.
2. Decide once per request or job and pass the answer down. A flag read twice can change halfway through and leave half of each behavior.
3. Choose people by a stable key, so nobody flips between versions. Go from the team, to a small share, to larger ones. Move on only when the agreed signals had enough traffic to show a problem; quiet hours prove little.
4. Turning a flag off stops new use. It does not undo data already written. Before the first write, check that the old path can read what the new path stores. If it cannot, the flag is not a rollback, and the plan needs a tested repair.
5. When everyone is on and the watch period has passed, delete the flag, the old path, its tests and the setting in one change. Search for the name in code, configuration, dashboards and documents.

At each review, list flags past their date with their owner. One that must stay for good is a setting or a permission: rename it, document it and test it as one. For live exposure limits and abort rules, use the owning infrastructure guide.

**Before the first release, check:** tests, build, lint and types pass with no new warnings; review is done; no debugging output or open TODOs that block launch; errors are handled; no secrets in code; the dependency audit has no critical or high finding; input is validated and authorization is checked on every endpoint; security headers and CORS origins are set, with rate limits on login; the speed budget and bundle budget hold; keyboard use and screen-reader use work; environment variables, migrations, DNS, SSL, the CDN, a health check and error reporting are in place; the README, API docs, decision records and changelog are updated.

**Advance a rollout only when each metric is green.** Compare the canary with the baseline over 24 to 48 hours.

| Metric | Advance | Hold and investigate | Roll back |
| --- | --- | --- | --- |
| Error rate | within 10% of baseline | 10% to 100% above | more than 2x baseline |
| P95 latency | within 20% of baseline | 20% to 50% above | more than 50% above |
| Client JS errors | no new types | new, under 0.1% of sessions | new, over 0.1% of sessions |
| Business metrics | neutral or positive | down under 5% (may be noise) | down over 5% |

Roll back at once on a data-integrity problem, a security finding, or a spike in user reports.

**Watch these at every step:** error rate in total and by endpoint; response time at p50, p95 and p99; request volume; CPU, memory, database connection pool, disk and queue depth; Core Web Vitals (LCP, INP, CLS), client errors and page load time.

**Write a rollback plan before each release:** the triggers (error rate over 2x baseline, p95 over a set number of milliseconds, a named user complaint); the steps (turn the flag off, or redeploy the previous version with `git revert` and push); the check afterwards (health, error monitoring) and who is told. For data, name each migration's verified rollback and say whether the new feature's data is kept or removed. Record the time each route takes: a flag under a minute, a redeploy under five, a database rollback under fifteen.
