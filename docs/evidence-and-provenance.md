# Evidence and provenance

Record before destroying the runtime:

- repository URL, branch, commit, dirty-tree status, and binary diff digest;
- image references, local image IDs, registry digests, and OCI labels;
- rendered configuration and exact commands;
- baseline, transition, recovery, and failure results;
- request IDs, response status, provider or ingress attribution, and exact trace IDs;
- overlay or serving revisions where the application exposes them;
- restart counts, process IDs, and teardown status.

Use an evidence manifest with explicit `demonstrated`, `configured`, `inferred`,
and `limitations` sections. A failed transition remains a failed transition;
do not turn a metric change into a routing claim without observing the route
change.
