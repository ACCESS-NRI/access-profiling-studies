---
summary: ACCESS-AM3 n96e-3.0 on Cascade Lake loses efficiency steadily, from about 98% at 48 cores to 40% at 1152; its production 576 cores run at about 66%.
status: draft
models: [ACCESS-AM3]
components: [UM]
platforms: [gadi-cascade-lake]
tags: [scaling]
obtained_with:
  - configuration: ACCESS-NRI/access-am3-configs@release-n96e-3.0
    model_version: UM v13.8, JULES vn7.8
confidence: medium
date: 2026-09-09
evidence:
  - studies/access-model-scaling/ACCESS-AM3/release-n96e-3.0/nci_access_am3.md@ac39fbfd3c2f
---

# ACCESS-AM3 n96e-3.0 loses efficiency steadily with cores

## Claim

The parallel efficiency of ACCESS-AM3 n96e-3.0 on Cascade Lake, relative to 24 cores, falls steadily with the
number of cores: from about 98% at 48 cores to about 40% at 1152 cores, a speedup of about 19. Its production
layout, 24 by 24 processes on 576 cores, runs at an efficiency of about 66%, a speedup of about 15.7.

## Evidence

- The [study](../studies/access-model-scaling/ACCESS-AM3/release-n96e-3.0/nci_access_am3.md) ran 24, 48, 96,
  144, 288, 576 and 1152 cores, one run each of 1 month ([cell 9][nb], [cell 15][nb]; [cell 5][nb] says a
  "Single 1h chunk" instead), and read the time of `atmos_main`, the run of the model without pre- and
  post-processing.
- The notebook's conclusions ([cell 15][nb]): "When compared to the base value of 24 CPU cores, we achieve a
  speedup of approximately 19x at 1152 cores (24 Cascade Lake nodes) - representing an efficiency of
  approximately 40%. Efficiency degrades steadily with core count, from around 98% at 48 cores down to 40% at
  1152 cores." and "In production, the process layout is 24 by 24 processes, which is a total of
  `24*24 = 576` CPU cores and corresponding to an approximate speedup of 15.7x, relative to 24 cores
  (efficiency of ~66%)."
- The times are 19770 s on 24 cores, 1256 s on 576 and 1030 s on 1152 (the table of the notebook's scaling
  plot, [cell 14][nb]).

## Caveats

- One run per size, so run-to-run variability is not known.
- The notebook explains the loss by "communication due to halo exchanges increasingly dominating as a proportion
  of total runtime", as each core owns only around 24 columns at 1152 cores ([cell 15][nb]). It shows no timer
  of the halo exchanges.
- The runs use neither OpenMP threads nor the UM's IO server ([cell 15][nb]).
- The configuration's repository, access-am3-configs, could not be read here. The UM version is the notebook's;
  the JULES version comes from the release notes of n96e-3.0
  ([5446/5](https://forum.access-hive.org.au/t/5446/5)).

[nb]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-AM3/release-n96e-3.0/nci_access_am3.ipynb
