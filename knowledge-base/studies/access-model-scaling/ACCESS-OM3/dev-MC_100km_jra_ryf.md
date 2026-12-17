---
summary: ACCESS-OM3 MC_100km_jra_ryf (dev) on 0.5 to 4 Sapphire Rapids nodes falls below 60% efficiency at 4 nodes; CICE6 scales worse than MOM6.
models: [ACCESS-OM3]
components: [MOM6, CICE6, ESMF]
platforms: [gadi-sapphire-rapids]
tags: [scaling, layout, decomposition]
progress: complete
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@7d4166c9e812306edf10a9bfe843739916c3e0e1
    branch: dev-MC_100km_jra_ryf
    model_version: access-om3/2026.05.004
evidence:
  - https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-OM3/dev-MC_100km_jra_ryf.ipynb
revision: ac39fbfd3c2f
date: 2026-10-06
---

# Strong scaling of ACCESS-OM3 MC_100km_jra_ryf

This page is a stub. Its text is in a pull request of its own, reviewed by someone who knows its subject, and replaces this line when it merges.
