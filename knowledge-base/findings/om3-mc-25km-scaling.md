---
summary: ACCESS-OM3 MC_25km_jra_ryf on Sapphire Rapids drops to about 80% efficiency at 4 nodes and below 60% at 32; production runs use 26 nodes, at about 60%.
status: draft
models: [ACCESS-OM3]
components: [MOM6, CICE6]
platforms: [gadi-sapphire-rapids]
tags: [scaling]
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@29ccf118e5bdc09a246d339ac64f330c5b2e9473
    branch: dev-MC_25km_jra_ryf
    model_version: access-om3/2026.05.004
confidence: medium
date: 2026-10-06
evidence:
  - studies/access-model-scaling/ACCESS-OM3/dev-MC_25km_jra_ryf.md@ac39fbfd3c2f
---

# ACCESS-OM3 at 25 km drops to about 80% efficiency at 4 nodes

## Claim

Taking the fastest partitioning of the cores between the components at each size, the parallel efficiency of
ACCESS-OM3 MC_25km_jra_ryf on Sapphire Rapids, relative to 1 node, drops quickly to about 80% at 4 nodes, and then
slowly to below 60% at 32 nodes. Its production runs use 26 nodes, at an efficiency of about 60%.

## Evidence

- The [study](../studies/access-model-scaling/ACCESS-OM3/dev-MC_25km_jra_ryf.md) ran 1, 2, 4, 8, 12, 16, 20, 26
  and 32 nodes, with one or more partitions of the cores at each size, one run each of 2 months, and ranked them by
  the time of `[ensemble] RunPhase1`, the time-stepping of the whole model.
- The notebook's analysis ([cell 13][nb]): "the parallel efficiency of the ACCESS-OM3 model quickly drops to 80%
  at 4 nodes and from there it slowly drops to below 60% at 32 nodes. Currently, the production runs are done
  using 26 nodes, with an efficiency of around 60%."
- The fastest layouts take 41775.22 s on 1 node, 2745.58 s on 26 nodes and 2251.97 s on 32 nodes (the table of
  the notebook's scaling plot, [cell 12][nb]).

## Caveats

- One run per layout, so run-to-run variability is not known.
- The runs were of 2 months, set by the notebook, while the configuration runs a year at a time.
- The configuration is a commit of a development branch, not a release.

[nb]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-OM3/dev-MC_25km_jra_ryf.ipynb
