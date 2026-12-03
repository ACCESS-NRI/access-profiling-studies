---
summary: In ACCESS-OM3 MCW_100km_era_iaf on Sapphire Rapids, WW3 scales well only up to 2 nodes of the whole model; beyond, its time falls much less.
status: draft
models: [ACCESS-OM3]
components: [WW3]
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

# WW3 scales well only up to 2 nodes in ACCESS-OM3 MCW_100km_era_iaf

## Claim

In ACCESS-OM3 MCW_100km_era_iaf on Sapphire Rapids, the time of WW3 (`[WAV] RunPhase1`) at the fastest layout
of each size scales well up to 2 nodes of the whole model, where WW3 has 90 cores, and falls much less beyond.

## Evidence

- The notebook's analysis ([cell 14][nb]): "WW3 scales well up to 2 nodes, and then the performance drops at
  higher node counts", and its summary ([cell 15][nb]): "WW3 scales well only up to 2 nodes".
- The fastest layouts give WW3 45, 90, 180, 255 and 345 cores on 1, 2, 4, 6 and 8 nodes (`wav_` in their names,
  in the [study](../studies/access-model-scaling/ACCESS-OM3/dev-MCW_100km_era_iaf.md)). The notebook plots the
  time of WW3 against its cores with the ideal slope ([cell 12][nb]), without a table.

## Caveats

- The time of WW3 is only plotted, and leaves out the communication between components. One run per layout.
- WW3 runs concurrently with the cores that CICE6, the coupler and the forcings share; the
  notebook says that the performance of the whole model is "dictated by CICE6 scaling" ([cell 14][nb]).
- The configuration is a commit of a development branch, not a release.

[nb]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-OM3/dev-MCW_100km_era_iaf.ipynb
