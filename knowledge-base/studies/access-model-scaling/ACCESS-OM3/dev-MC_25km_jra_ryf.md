---
summary: ACCESS-OM3 MC_25km_jra_ryf (dev) on 1 to 32 Sapphire Rapids nodes drops to 80% efficiency at 4 nodes and below 60% at 32; CICE6 limits scaling.
models: [ACCESS-OM3]
components: [MOM6, CICE6, ESMF]
platforms: [gadi-sapphire-rapids]
tags: [scaling, layout, decomposition]
progress: complete
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@29ccf118e5bdc09a246d339ac64f330c5b2e9473
    branch: dev-MC_25km_jra_ryf
    model_version: access-om3/2026.05.004   # loaded by the notebook's control options, as config.yaml does
evidence:
  - https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-OM3/dev-MC_25km_jra_ryf.ipynb
revision: ac39fbfd3c2f
date: 2026-10-06
---

# Strong scaling of ACCESS-OM3 MC_25km_jra_ryf

This page is a stub. Its text is in a pull request of its own, reviewed by someone who knows its subject, and replaces this line when it merges.
