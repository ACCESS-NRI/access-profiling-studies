---
summary: ACCESS-OM3 MCW_100km_era_iaf (with WW3) on Sapphire Rapids falls below 80% efficiency at 2 nodes, its production size, at about 75%.
status: draft
models: [ACCESS-OM3]
components: [MOM6, CICE6, WW3]
platforms: [gadi-sapphire-rapids]
tags: [scaling]
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@2c87c1f71dcd014a8ebbcac90334c0dbff82fb43
    branch: dev-MCW_100km_era_iaf
    model_version: access-om3/2026.05.003
confidence: medium
date: 2026-10-06
evidence:
  - studies/access-model-scaling/ACCESS-OM3/dev-MCW_100km_era_iaf.md@ac39fbfd3c2f
---

# ACCESS-OM3 at 100 km with waves falls below 80% efficiency at 2 nodes

## Claim

Taking the fastest partitioning of the cores between the components at each size, the parallel efficiency of
ACCESS-OM3 MCW_100km_era_iaf on Sapphire Rapids, relative to 1 node, drops to below 80% at 2 nodes. Its
production runs use 2 nodes, at an efficiency of about 75%. Beyond 4 nodes, the fastest layout on 6 nodes was
slower than the one on 4.

## Evidence

- The [study](../studies/access-model-scaling/ACCESS-OM3/dev-MCW_100km_era_iaf.md) ran 1, 2, 4, 6 and 8 nodes,
  with two or more partitions of the cores at each size, one run each, and ranked them by the time of
  `[ensemble] RunPhase1`, the time-stepping of the whole model.
- The notebook's analysis ([cell 14][nb]): "the parallel efficiency of the ACCESS-OM3 model quickly drops to
  less than 80% at 2 nodes" and "Currently, the production runs are done using 2 nodes, with an efficiency of
  around 75%."
- The fastest layouts take 21826.59 s on 1 node, 14370.51 s on 2, 11241.50 s on 4, 11489.87 s on 6 and
  8523.88 s on 8 (the table of the notebook's scaling plot, [cell 12][nb]).

## Caveats

- One run per layout, so run-to-run variability is not known: the notebook does not say whether the 6-node
  result is a property of the model or of that run.
- The notebook explains the poor scaling by "the coarse size of the grid, with limited data to parallelise over
  the available cores" ([cell 14][nb]), without a measurement of it.
- The configuration is a commit of a development branch, not a release.

[nb]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-OM3/dev-MCW_100km_era_iaf.ipynb
