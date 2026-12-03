---
summary: ACCESS-ESM1.6 piControl-2.0 scales near-ideally up to 5 Sapphire Rapids nodes, at above 90% efficiency; beyond 5 nodes its speedup plateaus.
status: draft
models: [ACCESS-ESM1.6]
components: [UM, MOM5, CICE5, OASIS3-MCT]
platforms: [gadi-sapphire-rapids]
tags: [scaling]
obtained_with:
  - configuration: ACCESS-NRI/access-esm1.6-configs@release-piControl-2.0
    model_version: access-esm1p6/pr221-2
confidence: medium
date: 2026-10-06
evidence:
  - studies/access-model-scaling/ACCESS-ESM1.6/piControl-2.0.md@ac39fbfd3c2f
---

# ACCESS-ESM1.6 piControl-2.0 scales near-ideally up to 5 nodes

## Claim

Taking the fastest partitioning of the cores between the UM, MOM5 and CICE5 at each size, ACCESS-ESM1.6
piControl-2.0 keeps a parallel efficiency above 90%, relative to 1 node, from 1 up to 5 Sapphire Rapids nodes
(104 to 520 cores). Beyond 5 nodes, its speedup plateaus: the fastest layouts take 3247.08 s on 5 nodes,
3077.56 s on 6 and 3077.46 s on 8. The released configuration runs on 5 nodes.

## Evidence

- The [study](../studies/access-model-scaling/ACCESS-ESM1.6/piControl-2.0.md) ran 1, 2, 3, 4, 5, 6 and 8 nodes,
  with one or more partitions of the cores at each size, one run each, for the configuration's year. It ranks
  them by `payu_model_run_duration_seconds`, the time Payu spent running the model.
- The notebook's summary ([cell 14][nb]): "Near-ideal scaling up to 5 nodes, with efficiency above 90%. Beyond
  that, speedup drops off and plateaus." and "The released configuration uses 5 nodes, right at the edge of
  the near-ideal scaling range."
- The timings of the fastest layouts are in the table of the notebook's scaling plot ([cell 12][nb]).

## Caveats

- The runs loaded the prerelease module `access-esm1p6/pr221-2`, not the `access-esm1p6/2026.04.002` that the
  release's `config.yaml` loads. Why, and how the two builds differ, is not stated.
- One run per layout, so run-to-run variability is not known.
- What makes the speedup plateau is not measured. The notebook suggests "the serial fraction of work (Amdahl's
  law) and the communication overhead between the components" ([cell 13][nb]), and its first revision
  ([8e62c3a](https://github.com/ACCESS-NRI/access-model-scaling/blob/8e62c3aa8ae028868a13db63adcb141572a023a5/ACCESS-ESM1.6/piControl-2.0.ipynb))
  blamed I/O.

[nb]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-ESM1.6/piControl-2.0.ipynb
