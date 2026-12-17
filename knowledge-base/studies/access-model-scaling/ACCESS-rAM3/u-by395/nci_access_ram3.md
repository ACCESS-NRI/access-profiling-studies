---
summary: ACCESS-rAM3 u-by395 nests (UM v13.5) on 24 to 576 Cascade Lake cores each; text says ~20x (81%) for 2nd nest, ~16x (65%) for 1st; its figure shows less.
models: [ACCESS-rAM3]
components: [UM]
platforms: [gadi-cascade-lake]
tags: [scaling, decomposition]
progress: complete
obtained_with:
  - configuration: u-by395/nci_access_ram3@unknown
    model_version: UM v13.5
    note: >-
      The notebook checks the Rose suite out with rosie checkout u-by395/nci_access_ram3 and states no revision
      (cell 4). It states UM v13.5 (cell 14) but no JULES version. The suite is on the Met Office's MOSRS, and
      could not be read.
evidence:
  - https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-rAM3/u-by395/nci_access_ram3.ipynb
revision: ac39fbfd3c2f
date: 2026-09-01
---

# Strong scaling of the ACCESS-rAM3 nests of u-by395

This page is a stub. Its text is in a pull request of its own, reviewed by someone who knows its subject, and replaces this line when it merges.
