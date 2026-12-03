---
summary: ACCESS-rOM3 Pan-Antarctic 4 km scales almost linearly from 5 to 24 Sapphire Rapids nodes, to about 70% at 60; production runs use 48 nodes, at about 80%.
status: draft
models: [ACCESS-rOM3]
components: [MOM6, CICE6]
platforms: [gadi-sapphire-rapids]
tags: [scaling]
obtained_with:
  - configuration: claireyung/access-om3-configs@b4372bea8f614b57a82e4cbcb427a2f71f2d39e6
    branch: access-rom3-panan4km-iceshelf
    model_version: access-om3/pr189-19
confidence: medium
date: 2026-10-06
evidence:
  - studies/access-model-scaling/ACCESS-rOM3/panan4km_iceshelf.md@ac39fbfd3c2f
---

# ACCESS-rOM3 Pan-Antarctic 4 km scales almost linearly up to 24 nodes

## Claim

Taking the fastest partitioning of the cores between the components at each size, ACCESS-rOM3's Pan-Antarctic
4 km configuration with ice shelves on Sapphire Rapids scales almost linearly from 5 to 24 nodes, relative to 5
nodes; its efficiency then falls, to about 70% at 60 nodes. Its production runs use 48 nodes, at an efficiency of
about 80%. It does not run on fewer than 5 nodes, for lack of memory.

## Evidence

- The [study](../studies/access-model-scaling/ACCESS-rOM3/panan4km_iceshelf.md) ran 5, 8, 12, 24, 36, 48 and 60
  nodes, with one or more partitions of the cores at each size, one run each, and ranked them by the time of
  `[ensemble] RunPhase1`, the time-stepping of the whole model.
- The notebook's analysis ([cell 13][nb]): "the ACCESS-rOM3 model manages to keep an almost linear scaling up to
  24 nodes. After that, the efficiency starts dropping, reaching around 70% for 60 nodes. Currently, the
  production runs are done using 48 nodes, where the efficiency is at around 80%."
- On the sizes ([cell 4][nb]): "the memory requirements for this configuration are quite large and the minimum
  number of nodes were this configuration runs successfully is 5 nodes".
- The fastest layouts take 59884.63 s on 5 nodes, 12447.06 s on 24, 7770.51 s on 48 and 7008.10 s on 60 (the
  table of the notebook's scaling plot, [cell 12][nb]).

## Caveats

- The configuration is a branch of a personal fork, and the model a prerelease build, `access-om3/pr189-19`.
- One run per layout, so run-to-run variability is not known.
- The reference is 5 nodes, not 1, so the efficiencies are relative to a size that already runs in parallel.

[nb]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-rOM3/panan4km_iceshelf.ipynb
