---
summary: ACCESS-OM3 MC_100km_jra_ryf on Sapphire Rapids falls below 60% parallel efficiency at 4 nodes; its production runs use 3 nodes, at about 60%.
status: draft
models: [ACCESS-OM3]
components: [MOM6, CICE6]
platforms: [gadi-sapphire-rapids]
tags: [scaling]
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@7d4166c9e812306edf10a9bfe843739916c3e0e1
    branch: dev-MC_100km_jra_ryf
    model_version: access-om3/2026.05.004
confidence: medium
date: 2026-10-06
evidence:
  - studies/access-model-scaling/ACCESS-OM3/dev-MC_100km_jra_ryf.md@ac39fbfd3c2f
---

# ACCESS-OM3 at 100 km falls below 60% efficiency at 4 nodes

## Claim

Taking the fastest partitioning of the cores between the components at each size, the parallel efficiency of
ACCESS-OM3 MC_100km_jra_ryf on Sapphire Rapids, relative to half a node, falls below 60% at 4 nodes. Its
production runs use 3 nodes, at an efficiency of about 60%.

## Evidence

- The [study](../studies/access-model-scaling/ACCESS-OM3/dev-MC_100km_jra_ryf.md) ran half a node and 1, 2, 3
  and 4 nodes, with two or more partitions of the cores at each size, one run each, and ranked them by the time of
  `[ensemble] RunPhase1`, the time-stepping of the whole model.
- The notebook's analysis ([cell 13][nb]): "the parallel efficiency the ACCESS-OM3 model quickly drops to less
  than 60% at 4 nodes, while still achieving acceptable efficiencies for less nodes" and "Currently, the
  production runs are done using 3 nodes, with an efficiency of around 60%."
- The fastest layouts take 10553.38 s on half a node and 2491.51 s on 4 nodes (the table of the notebook's
  scaling plot, [cell 12][nb]).

## Caveats

- One run per layout, so run-to-run variability is not known. Layouts whose runs failed were left out.
- The notebook explains the poor scaling by "the coarse size of the grid, with limited data to parallelise over
  the available cores" ([cell 13][nb]), without a measurement of it.
- The configuration is a commit of a development branch, not a release.

[nb]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-OM3/dev-MC_100km_jra_ryf.ipynb
