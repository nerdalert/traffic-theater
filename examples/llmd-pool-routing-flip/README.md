# llm-d pool routing flip

This example demonstrates a score-driven provider preference change:

```text
Direct pressure on Pool A
  -> EPP queue rises
  -> Grid observes and scores
  -> rank changes and overlay R2 is published
  -> Praxis serves R2
  -> new consumer traffic moves to Pool B
  -> exact Pool B trace is opened
```

Pressure must target Pool A directly so the normal consumer traffic cannot
redirect the workload being used as the cause. The recording must wait for the
semantic overlay and serving-revision barrier. This proves a preference/rank
flip, not metric-derived weighted traffic. llm-d/EPP remains responsible for
endpoint selection inside the selected pool.
