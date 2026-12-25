# Environments, delivery and defensive checks

Use approved inventories, sanitized configuration summaries and disposable fixtures. No live probing, privilege changes, installations, publication, or infrastructure mutations follow from these procedures. Give the operator a decision, evidence and safe stopping point.

## Build a reproducible package

Inventory supported architectures, interpreter, package manager, lockfile, build inputs and required runtime files. Resolve conflicting lockfiles from project policy, not modification date. For a Python package build a wheel in an isolated environment and install only the wheel and declared dependencies into a fresh runtime fixture. Check entry points, package data, shared libraries, path handling and exit codes. Test offline installation only against an approved complete cache.

For containers keep compilers out of the runtime stage, pin the base and dependencies, copy an allowlisted artifact set and test as the intended non-root identity. A working developer shell can hide an undeclared binary. Compare two clean builds including architecture, file list, timestamps and provenance. Investigate unexpected drift before updating a freeze lock. Return image identity, component inventory, smoke results and unsupported targets; an image build alone is not a start test.

For a Flox environment the manifest is the input. Pin each declared package to the lock, list per-platform packages explicitly and confirm that every supported system resolves. When two packages conflict, settle the lock by project policy rather than by repeated installs. Activate the environment in a clean shell so the build uses the declared tools, not the developer's global ones, and declare local services in the manifest with a fixture port rather than a shared one.

For a Windows Python application, compile with an explicit include and exclude list for modules, and record each exclusion with its reason. Slim the output folder by removing caches, tests and docs, then measure the DLL footprint by dependency so the largest libraries can be replaced with lighter builds. Bundle the VC++ runtime that matches the architecture, and build the installer from a versioned template. Test the installer on a clean Windows image by installing, launching and uninstalling, and confirm no files remain.

## Gate a rollout by customer outcomes

Trace ingress → service → ready instance → database → queue → finished customer action. Check Terraform plan scope, workspace, replacement count and dependencies against approved intent. Separate container startup, readiness for traffic and liveness. A shared dependency outage should not trigger a restart storm. Verify network routes and target ports against the intended service without widening exposure.

Set a baseline, minimum sample, observation window, owner and abort thresholds before exposure. Compare matched cohorts for error rate, tail latency, worker lag, resource saturation and domain outcomes. Example: HTTP success stays at 99.9% while oldest export grows from 1 to 14 minutes against a 5-minute limit. Halt promotion. Check worker image, consumer registration and compatible schema before recommending rollback. If old code cannot read new writes, prefer containment and a tested forward repair. Verify recovery by draining backlog and completing a synthetic export, not merely counting ready pods.

For Kubernetes manifests, check probes by their arithmetic: the longest tolerated start is failureThreshold times periodSeconds, so 30 failures at 5 seconds allows 150 seconds before a restart. Grant the service account only the verbs it needs, add a PodDisruptionBudget before scaling down, and leave replica count to the autoscaler rather than fixing it in the manifest. Use a Job for one-off work. When a rollout misbehaves, inspect the pod, plan the rollback and check for pod churn before blaming the image.

## Triage an owned network from supplied evidence

Draw the intended path using the owner's diagram and dated snapshots. Label interface, segment, address source, gateway, intended resolver and permitted destinations. Compare deltas over the same interval: a historical error counter is not current packet loss. Separate physical link instability, address assignment, routing and name resolution. For routed networks distinguish session state, accepted routes, chosen route and actual forwarding. For remote access distinguish tunnel availability from a permitted return route.

Example: leases and approved numeric destinations still work, but the newly advertised resolver belongs to a disallowed segment. Compare the old and new service bindings and the intended access matrix. Recommend restoring the known-good resolver assignment in a lab rather than loosening segmentation. For configuration automation use a fixture parser and a proposed diff, not a device session. Require an independent recovery path and evidence that permitted and prohibited flows both match policy before a change is considered.

For a new or planned home network, write a design before any device changes. Choose each device's role (gateway, switch or access point) from the owner's needs, plan addresses in reserved ranges with DHCP reservations for servers and printers, and name internal hosts under home.arpa. Note cabling and UPS needs. Offer a beginner plan and a VLAN-ready plan that leaves room for segmentation later. The output is a plan for the owner to apply, not a configuration push.

For Pi-hole, plan the change rather than run it. Pin the release image tag, give the Pi a static address before any DNS change, and point DHCP at it only after it answers queries. Keep blocklists to a reviewed set with a scheduled gravity refresh, add local records for internal names, and document any DNS-over-HTTPS upstream through a pinned cloudflared proxy. Confirm the router and Pi-hole are not both serving DHCP. For troubleshooting, read the query log and resolver status before changing settings, and keep a fallback resolver ready for recovery.

For VLAN segmentation, write the design first: a table of VLAN IDs, SSID-to-VLAN mapping, and which ports are trunks and which are access ports. Order firewall rules so the allow for the DNS resolver sits above the RFC1918 block, because the first match wins. After each rule change, test isolation: an IoT device should fail to reach trusted devices and succeed at the resolver. Present the firewall change as a proposal for the owner, with its rollback step written first.

For a WireGuard VPN, plan one key pair per device and keep private keys out of version control. Choose split tunnel (only home subnets in AllowedIPs) or full tunnel (0.0.0.0/0 and ::/0) explicitly. Set PersistentKeepalive on mobile clients and scope forwarding rules to the VPN interface instead of a blanket accept. Check the last handshake with the status command before blaming routes, use dynamic DNS for a changing home address, and confirm the return route exists before calling the tunnel working.

## Verify access policy and dependency provenance

Write a matrix of synthetic principal, tenant, resource, operation and expected decision. Apply deny-by-default rules at the service boundary, not just in navigation. Check the same scope on lookups, updates, exports, cache hits and queued jobs. For Laravel and Rails verify scoped binding, policy and writable fields together; for Spring and Quarkus verify container-enforced method policy in a booted fixture. In Perl keep external values as bound data and encode for the output context. Include absent identity, revoked role and same resource ID in another tenant. Denials must create no effect and log no private payload.

For an approved sanitized manifest, distinguish an exact reviewed version or immutable artifact from a moving tag, range or unresolved variable. Record the selector location and verification gap without expanding variables, contacting registries or running servers. Recommend checking the approved lock and provenance. Mutability is a repeatability concern, not evidence of compromise.

## Inspect a tool installation without changing it

Start with the requested task and a user-approved inventory. For each candidate note owner, supported host, compatibility metadata, declared inputs, access scope, invocation mode and evidence of current use. A directory, terminal tab or cached command proves neither activation nor successful execution. Distinguish selected project and working directory from a similarly named workspace. Do not inspect secrets, startup scripts or hidden skill bodies.

For a repeated task select one visible, allowed primary workflow with a dry example and a stop condition. Keep occasional specialist tools on demand. Classify unsupported metadata, version drift, missing dependencies and duplicate names separately. Mark stale items for owner review, never removal on age alone. A change proposal needs a pinned source, verified ownership, affected hosts, trial fixture and undo steps. If the host cannot expose a capability, give the manual alternative and the exact gap.

Map a described workflow to a command family before running anything. Read the commands directory live rather than from memory, group names by shared prefix and place unprefixed commands as singletons by hand. For the matched family, give the run order as an exact sequence and name the condition that ends it, such as a retry bound or a budget limit. Recommend the family and leave execution to the operator. A request about one command's documentation belongs with the guide for that tool, not here.

## Simulate hooks before enforcement

Write a truth table for event, action, normalized path, origin and expected outcome. Split advisory checks from mandatory gates. Use fixture events rather than active hooks: a source edit should yield one proposed format, a read no action, and a formatter-originated edit no recursion. Match path components rather than loose substrings. Reject ambiguous targets for protected writes and explain the reason without echoing the payload.

Keep input as data, limit execution time and output, and define behavior for invalid events, cancellation and missing dependencies. Compare formatting twice for idempotence and verify unrelated files stay unchanged. Document the event version, observed false positives, owner and recovery path. Never change the host's permission policy to get a passing test.
