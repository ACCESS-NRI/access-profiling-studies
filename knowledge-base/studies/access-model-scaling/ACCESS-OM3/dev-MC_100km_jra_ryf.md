---
summary: ACCESS-OM3 MC_100km_jra_ryf (dev) on 0.5 to 4 Sapphire Rapids nodes falls below 60% efficiency at 4 nodes; CICE6 scales worse than MOM6.
status: draft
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

## Question

How do the time-stepping run time, speedup and parallel efficiency of the [ACCESS-OM3](../../../models/access-om3.md)
MC 100km JRA RYF configuration change from half a node to 4 Sapphire Rapids nodes, taking the fastest
partitioning of the cores between the components at each size, and how do [MOM6](../../../components/mom6.md)
and [CICE6](../../../components/cice.md) scale within it ([cell 4][nb], [cell 13][nb])? The notebook was
announced as new scaling data on 2026-09-30 ([5426/10](https://forum.access-hive.org.au/t/5426/10)).

## Setup

Cells are numbered from 0, in the order of the [notebook][nb] at `ac39fbf`.

- **Packages** ([cell 1][nb]): access.config.utils 0.5, access.profiling 0.2, payu 1.3.6,
  experiment_generator 0.10.2, experiment_runner 0.3.2.
- **Configuration**: commit `7d4166c` (2026-09-23, "Cherry-pick commits from #1715 (#1724)") of the branch
  `dev-MC_100km_jra_ryf` of access-om3-configs ([cell 3][nb]). The notebook does not change the modules, so the
  model is the `access-om3/2026.05.004` that its config.yaml loads
  ([config.yaml](https://github.com/ACCESS-NRI/access-om3-configs/blob/7d4166c9e812306edf10a9bfe843739916c3e0e1/config.yaml#L18-L22)).
  It removes the postscript and the memory request, turns off the manifest's check of the executable, and turns
  on ESMF's profiling summary (`ESMF_RUNTIME_PROFILE: "on"`, `ESMF_RUNTIME_PROFILE_OUTPUT: "SUMMARY"`)
  ([cell 6][nb]).
- **Components**: MOM6 ocean and CICE6 sea ice, coupled through the NUOPC coupler of ESMF; the atmosphere and
  runoff are forcings. The atmosphere, coupler, runoff and CICE6 share the same cores and run concurrently with
  MOM6 ([cell 13][nb]). The ocean, sea ice, atmosphere and runoff are all given the 360 × 324 grid
  ([cell 3][nb]).
- **Sizes**: 0.5, 1, 2, 3 and 4 nodes of 104 cores ([cell 5][nb]). Production runs use 3 nodes ([cell 13][nb]).
- **Allocation strategy** ([cell 5][nb]): MOM6 gets at least 85% of the cores and the shared group (CICE6,
  coupler, runoff, atmosphere) at least 5%; MOM6's core count is a multiple of 2 from 1 node up (of 1 at half a
  node); CICE6 subdomains have an aspect ratio of at most 1.5; layouts that leave more than 1% of the cores
  unused are rejected. The search found 2, 6, 18, 26 and 50 layouts for the five sizes.
- **Run length**: the notebook does not change it; the configuration runs 1 year (`stop_n = 1`,
  `stop_option = nyears` in
  [nuopc.runconfig](https://github.com/ACCESS-NRI/access-om3-configs/blob/7d4166c9e812306edf10a9bfe843739916c3e0e1/nuopc.runconfig#L278-L279)).
- **Repeats**: one run per layout, access-profiling's default
  ([payu_manager.py](https://github.com/ACCESS-NRI/access-profiling/blob/v0.2/src/access/profiling/payu_manager.py#L52)).
- **Regions read**, all as `tmax` of the ESMF summary ([cell 11][nb], [cell 12][nb]): `[ensemble] RunPhase1` for
  the full model (it ranks the layouts and gives speedup and efficiency), `[OCN] RunPhase1` for MOM6 and
  `[ICE] RunPhase1` for CICE6. These are the time-stepping part of the run, without initialisation and
  finalisation; the per-component times also leave out the communication between components ([cell 13][nb]).
  Speedup and efficiency are relative to half a node ([cell 13][nb]).
- **Failed layouts**: the parse step reports several layouts as "not completed (status: FAILED)" and skips them,
  for example `om3-layout_MC-100km_atm_12_cpl_12_ice_3x4_ocn_194_rof_12` ([cell 10][nb]). The fastest layouts
  are chosen "ignoring layouts that failed" ([cell 11][nb]).
- **Date**: the notebook does not state when the runs were made. The `date` is that of the last commit that
  changed the notebook (`ac39fbf`, "Rerun all payu-based notebooks using latest releases of access-profiling and
  access-config-utils.").

## Results

Fastest layout and time of each size ([cell 11][nb], [cell 12][nb]), in order of increasing cores
([manager.py](https://github.com/ACCESS-NRI/access-profiling/blob/v0.2/src/access/profiling/manager.py#L637-L639)):

| Cores used | Fastest layout | `[ensemble] RunPhase1` (s) |
|---|---|---|
| 52 | `om3-layout_MC-100km_atm_4_cpl_4_ice_2x2_ocn_48_rof_4` | 10553.38 |
| 104 | `om3-layout_MC-100km_atm_12_cpl_12_ice_4x3_ocn_92_rof_12` | 6093.53 |
| 208 | `om3-layout_MC-100km_atm_24_cpl_24_ice_6x4_ocn_184_rof_24` | 3888.29 |
| 312 | `om3-layout_MC-100km_atm_42_cpl_42_ice_7x6_ocn_268_rof_42` | 2977.63 |
| 416 | `om3-layout_MC-100km_atm_60_cpl_60_ice_10x6_ocn_354_rof_60` | 2491.51 |

The per-component walltimes of the full model, MOM6 and CICE6 are only plotted, on log-log axes against their
own cores, without a table ([cell 12][nb]). The notebook's reading ([cell 13][nb]): the parallel efficiency
"quickly drops to less than 60% at 4 nodes, while still achieving acceptable efficiencies for less nodes";
production runs use 3 nodes, "with an efficiency of around 60%"; and "CICE6 does not scale as well as MOM6,
which is well known, and is a clear scaling bottleneck".

## Summary

The notebook's own summary ([cell 14][nb]), for commit `7d4166c` with `access-om3/2026.05.004` on Sapphire
Rapids:

- Efficiency drops quickly with node count, falling below 60% at 4 nodes. "This is expected for a coarse grid,
  where there is too little work to spread across many cores." The analysis says the poor scaling "is due to the
  coarse size of the grid, with limited data to parallelise over the available cores" ([cell 13][nb]).
- Current production runs use 3 nodes, at roughly 60% parallel efficiency.
- CICE6 scales worse than MOM6 and is a clear limiting factor.

Caveats: one run per layout, and layouts whose runs failed are left out. Findings drawn from this study are
listed under [ACCESS-OM3 findings](../../../INDEX.md#findings-access-om3).

## Revisions

- [`cf02bad`](https://github.com/ACCESS-NRI/access-model-scaling/blob/cf02bad74de1c2b66b76bcb7c7f056309ec2734e/ACCESS-OM3/dev-MC_100km_jra_ryf.ipynb)
  (2026-09-29), "OM3 100k RYF scaling notebook (#20)" ("Add dev-MC_100km_jra_ryf notebook."): the same commit
  `7d4166c` and no module override; development versions of the packages (access.config.utils
  0.5.dev3+g45c8354dc, access.profiling 0.2.dev39+g4e244fb8b, experiment_generator 0.10.3.dev1+g93564c8e5); the
  same fastest layouts, timings and text. Its parse step reported no failed layouts.

## Open questions

- Why the failed layouts failed, and whether any of them would have been faster, is not stated.
- The notebook calls CICE6's poorer scaling "well known" without a reference or a table of component times.
- Run-to-run variability is not measured (see [run-to-run variability](../../../methodology/run-to-run-variability.md)).
- The study ran a commit of a development branch; how it carries over to a release is not stated.

[nb]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-OM3/dev-MC_100km_jra_ryf.ipynb
