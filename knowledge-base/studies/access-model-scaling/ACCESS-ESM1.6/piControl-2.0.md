---
summary: ACCESS-ESM1.6 piControl-2.0 on 1 to 8 Sapphire Rapids nodes scales near-ideally up to 5 nodes (efficiency above 90%), then its speedup plateaus.
models: [ACCESS-ESM1.6]
components: [UM, MOM5, CICE5, OASIS3-MCT]
platforms: [gadi-sapphire-rapids]
tags: [scaling, layout, decomposition]
progress: complete
obtained_with:
  - configuration: ACCESS-NRI/access-esm1.6-configs@release-piControl-2.0
    model_version: access-esm1p6/pr221-2   # loaded by the notebook, not the release's access-esm1p6/2026.04.002
evidence:
  - https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-ESM1.6/piControl-2.0.ipynb
revision: ac39fbfd3c2f
date: 2026-10-06
---

# Strong scaling of ACCESS-ESM1.6 piControl-2.0

This page is a stub. Its text is in a pull request of its own, reviewed by someone who knows its subject, and replaces this line when it merges.
