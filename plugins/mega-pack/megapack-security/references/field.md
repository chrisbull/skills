# Local control checks

## Example policy fixture

Use invented accounts A and B in a local policy function with a recording sink. For this policy only, the owner of A may view and export A; a helper assigned to A may view but not export it. Neither may access B.

| Actor | View A | Export A | View B | Export B |
|---|---|---|---|---|
| Owner A | allow | allow | deny | deny |
| Helper A | allow | deny | deny | deny |
| Unassigned | deny | deny | deny | deny |

Assert no file, queued job or business mutation for every denied operation. For a delayed export, re-evaluate current authority before delivery; assignments can change. A denial audit event should contain only the permitted metadata.

## A safe failure event

Keep event class, generated run ID, stage, status and a bounded reason code. Put a unique invented marker in a test comment and a nested test exception. Exercise success, rejection and fallback formatting locally; verify the marker is absent from each captured event and required fields remain. Restrict access to the sink and document its expiry. Do not use real customer records as fixtures.

## Separate purpose from role

A support operator can troubleshoot one assigned import. That purpose does not authorize raw customer export. Describe the minimum diagnostic view, bind retrieval to the assignment and record only the action category and result. Exercise the same policy in direct and queued paths with a revoked assignment, and confirm aggregate views cannot reveal excluded records through counts. If the policy is unspecified, leave the case denied pending a decision by its owner.

Local comparison points (names only, not dependencies): observability-and-instrumentation, api-and-interface-design, accessibility-engineering.
