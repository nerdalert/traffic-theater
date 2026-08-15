# GLB ingress consistent hash

This example uses a healthy ingress set and a session key:

```text
Healthy east + west + X-Edge-Session-Id
  -> consistent hash selects an ingress
  -> repeated session remains stable

Withdraw east
  -> east leaves the healthy set
  -> affected sessions remap to west

Restore east
  -> east rejoins the set
  -> new sessions can reach both edges
```

It is not a preferred-primary ingress demo. Recovery proves re-entry into the
healthy set, not that all new traffic returns to east. Provider selection is a
separate Grid/Praxis decision after ingress selection.

Keep provider-drain failures, image-loading fixes, and UI healthy-set features
as separate findings unless they are independently validated.
