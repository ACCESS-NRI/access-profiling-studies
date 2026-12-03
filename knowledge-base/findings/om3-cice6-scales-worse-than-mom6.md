---
summary: In three ACCESS-OM3 configurations on Sapphire Rapids, CICE6 scales worse than MOM6, and the studies call it a limit to the scaling of the model.
status: draft
models: [ACCESS-OM3]
components: [MOM6, CICE6]
platforms: [gadi-sapphire-rapids]
tags: [scaling, load-balance]
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@7d4166c9e812306edf10a9bfe843739916c3e0e1
    branch: dev-MC_100km_jra_ryf
    model_version: access-om3/2026.05.004
  - configuration: ACCESS-NRI/access-om3-configs@29ccf118e5bdc09a246d339ac64f330c5b2e9473
    branch: dev-MC_25km_jra_ryf
    model_version: access-om3/2026.05.004
  - configuration: ACCESS-NRI/access-om3-configs@2c87c1f71dcd014a8ebbcac90334c0dbff82fb43
    branch: dev-MCW_100km_era_iaf
    model_version: access-om3/2026.05.003
confidence: medium
date: 2026-10-06
evidence:
  - studies/access-model-scaling/ACCESS-OM3/dev-MC_100km_jra_ryf.md@ac39fbfd3c2f
  - studies/access-model-scaling/ACCESS-OM3/dev-MC_25km_jra_ryf.md@ac39fbfd3c2f
  - studies/access-model-scaling/ACCESS-OM3/dev-MCW_100km_era_iaf.md@ac39fbfd3c2f
---

# CICE6 scales worse than MOM6 in ACCESS-OM3

## Claim

In the ACCESS-OM3 configurations MC_100km_jra_ryf, MC_25km_jra_ryf and MCW_100km_era_iaf on Sapphire Rapids,
the time of CICE6 falls further from the ideal than the time of MOM6 as each is given more cores, at the
fastest layout of each size, except at 32 nodes of MC_25km_jra_ryf, where the plot shows the two about as far
from it. The notebooks of all three studies call CICE6 a limit to the scaling of the model.

## Evidence

Each study plots the time of MOM6 (`[OCN] RunPhase1`) and of CICE6 (`[ICE] RunPhase1`), `tmax` of ESMF's
summary, against the cores of each component, with the ideal slope, in its notebook's cell 12.

- MC_100km_jra_ryf, from half a node to 4 nodes ([study](../studies/access-model-scaling/ACCESS-OM3/dev-MC_100km_jra_ryf.md)):
  "The per-component data indicates that CICE6 does not scale as well as MOM6, which is well known, and is a
  clear scaling bottleneck" ([cell 13][nb100]).
- MC_25km_jra_ryf, from 1 to 32 nodes ([study](../studies/access-model-scaling/ACCESS-OM3/dev-MC_25km_jra_ryf.md)):
  "The per-component data indicates that CICE6 does not scale when compared with MOM6, especially for low node
  counts. The poor scaling of CICE6 with respect to MOM6 is well known, and is a clear scaling bottleneck"
  ([cell 13][nb25]).
- MCW_100km_era_iaf, from 1 to 8 nodes ([study](../studies/access-model-scaling/ACCESS-OM3/dev-MCW_100km_era_iaf.md)):
  "The per-component data indicates that CICE6 scales poorly at low node counts", with "the overall
  performance of the full model dictated by CICE6 scaling" ([cell 14][nbmcw]).

## Caveats

- The times of the components are only plotted, not tabulated, and leave out the communication between
  components. Each layout ran once.
- In the plot of MC_100km_jra_ryf, the time of CICE6 is below the time of MOM6 at every size, so that plot does
  not show how much of the time of the whole model CICE6 sets. In the plot of MCW_100km_era_iaf, the time of
  CICE6 is above the times of MOM6 and WW3 at every size.
- The notebooks call CICE6's poorer scaling "well known" without a reference.
- The configurations are commits of development branches, not releases.
- The study of ACCESS-rOM3's Pan-Antarctic configuration says the same of CICE6, as "likely the scaling
  bottleneck" ([study](../studies/access-model-scaling/ACCESS-rOM3/panan4km_iceshelf.md)).

[nb100]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-OM3/dev-MC_100km_jra_ryf.ipynb
[nb25]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-OM3/dev-MC_25km_jra_ryf.ipynb
[nbmcw]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-OM3/dev-MCW_100km_era_iaf.ipynb
