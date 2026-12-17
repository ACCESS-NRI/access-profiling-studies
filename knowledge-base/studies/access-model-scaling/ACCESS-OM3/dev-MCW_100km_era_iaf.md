---
summary: ACCESS-OM3 MCW_100km_era_iaf (dev, with WW3) on 1 to 8 Sapphire Rapids nodes falls below 80% efficiency by 2 nodes; CICE6 and WW3 limit scaling.
models: [ACCESS-OM3]
components: [MOM6, CICE6, WW3, ESMF]
platforms: [gadi-sapphire-rapids]
tags: [scaling, layout, decomposition, load-balance]
progress: complete
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@2c87c1f71dcd014a8ebbcac90334c0dbff82fb43
    branch: dev-MCW_100km_era_iaf
    model_version: access-om3/2026.05.003
evidence:
  - https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-OM3/dev-MCW_100km_era_iaf.ipynb
revision: ac39fbfd3c2f
date: 2026-10-06
---

# Strong scaling of ACCESS-OM3 MCW_100km_era_iaf

This page is a stub. Its text is in a pull request of its own, reviewed by someone who knows its subject, and replaces this line when it merges.
