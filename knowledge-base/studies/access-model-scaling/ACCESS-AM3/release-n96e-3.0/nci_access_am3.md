---
summary: ACCESS-AM3 n96e-3.0 (UM v13.8) on 24 to 1152 Cascade Lake cores gives about 19x speedup at 1152 cores (40% efficiency); production uses 576 cores at ~66%.
models: [ACCESS-AM3]
components: [UM]
platforms: [gadi-cascade-lake]
tags: [scaling, decomposition, halo-exchange, io]
progress: complete
obtained_with:
  - configuration: ACCESS-NRI/access-am3-configs@release-n96e-3.0
    model_version: UM v13.8, JULES vn7.8   # UM from the notebook (cell 15); both from forum 5446/5, release n96e-3.0
evidence:
  - https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-AM3/release-n96e-3.0/nci_access_am3.ipynb
revision: ac39fbfd3c2f
date: 2026-09-09
---

# Strong scaling of ACCESS-AM3 n96e-3.0

This page is a stub. Its text is in a pull request of its own, reviewed by someone who knows its subject, and replaces this line when it merges.
