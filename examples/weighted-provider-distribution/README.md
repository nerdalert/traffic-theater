# Weighted provider distribution

This example packages the reusable pattern for statistical weighted selection.
It uses a declared sample size, unique unbound requests, response attribution,
and a predeclared tolerance. It must not assert an exact sequence or imply that
provider scores automatically become weights.

## Proof contract

```text
Client -> consumer gateway -> intelligent route
                         +-> Provider A (60)
                         +-> Provider B (30)
                         `-> Provider C (10)
```

Prove the accepted overlay contains explicit weights, all candidates are in the
active group, requests succeed, and observed shares fall within the declared
tolerance. Record the random seed if the implementation supports one.

The package contains a topology slide, scoring overview, narration source,
production contract, and an evidence manifest template. Runtime credentials,
images, and generated media are intentionally excluded.
