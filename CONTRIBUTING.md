# Contributing

Keep shared code product-neutral. Put application-specific URLs, selectors,
deployment commands, and evidence interpretation in an example directory.

Before opening a change:

```bash
npm ci
npm test
git diff --check
```

Do not commit generated video, audio, browser profiles, credentials, cluster
state, or private infrastructure details. Keep commit messages wrapped at 72
columns and include a Signed-off-by trailer.
