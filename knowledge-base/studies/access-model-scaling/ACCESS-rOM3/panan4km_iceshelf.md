---
summary: ACCESS-rOM3 Pan-Antarctic 4 km with ice shelves (dev) on 5 to 60 Sapphire Rapids nodes scales near-linearly to 24 nodes; about 70% efficiency at 60.
models: [ACCESS-rOM3]
components: [MOM6, CICE6, ESMF]
platforms: [gadi-sapphire-rapids]
tags: [scaling, layout, decomposition, memory]
progress: complete
obtained_with:
  - configuration: claireyung/access-om3-configs@b4372bea8f614b57a82e4cbcb427a2f71f2d39e6
    branch: access-rom3-panan4km-iceshelf
    model_version: access-om3/pr189-19
evidence:
  - https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-rOM3/panan4km_iceshelf.ipynb
revision: ac39fbfd3c2f
date: 2026-10-06
---

# Strong scaling of ACCESS-rOM3 Pan-Antarctic 4 km with ice shelves

This page is a stub. Its text is in a pull request of its own, reviewed by someone who knows its subject, and replaces this line when it merges.
