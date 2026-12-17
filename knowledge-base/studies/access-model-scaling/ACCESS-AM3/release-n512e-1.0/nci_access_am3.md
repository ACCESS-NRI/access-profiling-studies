---
summary: ACCESS-AM3 n512e-1.0 (UM v13.8) on 576 to 4704 Cascade Lake cores gives about 6.9x speedup at 4704 cores (84%), after almost 120% efficiency at 1248.
models: [ACCESS-AM3]
components: [UM]
platforms: [gadi-cascade-lake]
tags: [scaling, decomposition, threading, io]
progress: complete
obtained_with:
  - configuration: ACCESS-NRI/access-am3-configs@release-n512e-1.0
    model_version: UM v13.8, JULES unknown
    note: >-
      The notebook states UM v13.8 (cell 16) but no JULES version. The AM3 release notes (forum 5446/5) name the
      release n512e-aeroclim-1.0, not release-n512e-1.0, so their versions are not used. access-am3-configs is
      private, so the suite could not be read.
evidence:
  - https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-AM3/release-n512e-1.0/nci_access_am3.ipynb
revision: ac39fbfd3c2f
date: 2026-09-09
---

# Strong scaling of ACCESS-AM3 n512e-1.0

This page is a stub. Its text is in a pull request of its own, reviewed by someone who knows its subject, and replaces this line when it merges.
