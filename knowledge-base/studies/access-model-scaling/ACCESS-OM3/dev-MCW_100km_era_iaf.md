---
summary: ACCESS-OM3 MCW_100km_era_iaf (dev, with WW3) on 1 to 8 Sapphire Rapids nodes falls below 80% efficiency by 2 nodes; CICE6 and WW3 limit scaling.
status: draft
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

## Question

How do the time-stepping run time, speedup and parallel efficiency of the [ACCESS-OM3](../../../models/access-om3.md)
MCW 100km ERA IAF configuration, which adds the [WW3](../../../components/ww3.md) wave model, change from 1 to 8
Sapphire Rapids nodes, taking the fastest partitioning of the cores between the components at each size, and how
do [MOM6](../../../components/mom6.md), [CICE6](../../../components/cice.md) and WW3 scale within it
([cell 4][nb], [cell 14][nb])? The notebook was announced as new scaling data on 2026-09-30
([5426/10](https://forum.access-hive.org.au/t/5426/10)).

## Setup

Cells are numbered from 0, in the order of the [notebook][nb] at `ac39fbf`.

- **Packages** ([cell 1][nb]): access.config.utils 0.5, access.profiling 0.2, payu 1.3.6,
  experiment_generator 0.10.2, experiment_runner 0.3.2.
- **Configuration**: commit `2c87c1f` (2026-09-23, "Cherry-pick commits from #1703 (#1723)") of the branch
  `dev-MCW_100km_era_iaf` of access-om3-configs ([cell 3][nb]). The notebook does not change the modules, so the
  model is the `access-om3/2026.05.003` that its config.yaml loads
  ([config.yaml](https://github.com/ACCESS-NRI/access-om3-configs/blob/2c87c1f71dcd014a8ebbcac90334c0dbff82fb43/config.yaml#L18-L22)).
  It removes the postscript and the memory request, turns off the manifest's check of the executable, and turns
  on ESMF's profiling summary (`ESMF_RUNTIME_PROFILE: "on"`, `ESMF_RUNTIME_PROFILE_OUTPUT: "SUMMARY"`)
  ([cell 6][nb]).
- **Components**: MOM6 ocean, CICE6 sea ice and WW3 waves, coupled through the NUOPC coupler of ESMF; the
  atmosphere and runoff are forcings. The atmosphere, coupler, runoff and CICE6 share the same cores and run
  concurrently with both MOM6 and WW3 ([cell 14][nb]). The ocean, sea ice, waves, atmosphere and runoff are all
  given the 360 × 324 grid ([cell 3][nb]).
- **Sizes**: 1, 2, 4, 6 and 8 nodes of 104 cores ([cell 5][nb]). Production runs use 2 nodes ([cell 14][nb]).
- **Allocation strategy** ([cell 5][nb]): MOM6 gets at least 45% of the cores, WW3 at least 40% and the shared
  group (CICE6, coupler, runoff, atmosphere) at least 5%; MOM6 gets at least 1.1 times the cores of WW3; MOM6's
  core count is a multiple of 20 from 5 nodes up and of 10 below, WW3's a multiple of 15 and the shared group's a
  multiple of 2; CICE6 subdomains have an aspect ratio of at most 1.5 from 5 nodes up and 2.5 below; layouts
  that leave more than 1% of the cores unused are rejected from 5 nodes up, more than 2% below (the code's
  comment says 1% throughout). The search found 2, 3, 14, 6 and 14 layouts for the five sizes.
- **Run length**: the notebook does not change it; the configuration runs 1 year (`stop_n = 1`,
  `stop_option = nyears` in
  [nuopc.runconfig](https://github.com/ACCESS-NRI/access-om3-configs/blob/2c87c1f71dcd014a8ebbcac90334c0dbff82fb43/nuopc.runconfig#L283-L284)).
- **Repeats**: one run per layout, access-profiling's default
  ([payu_manager.py](https://github.com/ACCESS-NRI/access-profiling/blob/v0.2/src/access/profiling/payu_manager.py#L52)).
- **Regions read**, all as `tmax` of the ESMF summary ([cell 11][nb], [cell 12][nb]): `[ensemble] RunPhase1` for
  the full model (it ranks the layouts and gives speedup and efficiency), `[OCN] RunPhase1` for MOM6,
  `[ICE] RunPhase1` for CICE6 and `[WAV] RunPhase1` for WW3. These are the time-stepping part of the run, without
  initialisation and finalisation; the per-component times also leave out the communication between components
  ([cell 14][nb]). Speedup and efficiency are relative to 1 node ([cell 14][nb]).
- **Date**: the notebook does not state when the runs were made. The `date` is that of the last commit that
  changed the notebook (`ac39fbf`, "Rerun all payu-based notebooks using latest releases of access-profiling and
  access-config-utils."); the experiments already existed then ("No new experiments to generate", [cell 6][nb]).

## Results

Fastest layout and time of each size ([cell 11][nb], [cell 12][nb]), in order of increasing cores
([manager.py](https://github.com/ACCESS-NRI/access-profiling/blob/v0.2/src/access/profiling/manager.py#L637-L639)):

| Total cores used | Fastest layout | `[ensemble] RunPhase1` (s) |
|---|---|---|
| 104 | `om3-layout_MCW-100km_atm_8_cpl_8_ice_4x2_ocn_50_rof_8_wav_45` | 21826.59 |
| 208 | `om3-layout_MCW-100km_atm_18_cpl_18_ice_6x3_ocn_100_rof_18_wav_90` | 14370.51 |
| 416 | `om3-layout_MCW-100km_atm_36_cpl_36_ice_9x4_ocn_200_rof_36_wav_180` | 11241.50 |
| 624 | `om3-layout_MCW-100km_atm_64_cpl_64_ice_8x8_ocn_300_rof_64_wav_255` | 11489.87 |
| 832 | `om3-layout_MCW-100km_atm_104_cpl_104_ice_13x8_ocn_380_rof_104_wav_345` | 8523.88 |

The per-component walltimes of the full model, MOM6, CICE6 and WW3 are only plotted, on log-log axes against the
cores of each component, without a table ([cell 12][nb]). The notebook's reading ([cell 14][nb]): the parallel
efficiency "quickly drops to less than 80% at 2 nodes"; production runs use 2 nodes, "with an efficiency of
around 75%"; "CICE6 scales poorly at low node counts; similarly WW3 scales well up to 2 nodes, and then the
performance drops at higher node counts"; and the overall performance of the full model is "dictated by CICE6
scaling".

## Summary

The notebook's own summary ([cell 15][nb]), for commit `2c87c1f` with `access-om3/2026.05.003` on Sapphire
Rapids:

- Efficiency drops quickly, falling below 80% by 2 nodes, "as the coarse grid offers too little work to spread
  across many cores".
- Current production runs use 2 nodes, at roughly 75% parallel efficiency.
- CICE6 scales poorly even at low node counts, and WW3 scales well only up to 2 nodes. Both lag behind MOM6,
  with CICE6 dictating overall model performance. The analysis calls this "well known" ([cell 14][nb]).

Caveats: one run per layout; only the whole-model time has a table. Findings drawn from this study are listed
under [ACCESS-OM3 findings](../../../INDEX.md#findings-access-om3).

## Revisions

- [`1e4f14c`](https://github.com/ACCESS-NRI/access-model-scaling/blob/1e4f14c2e1ae6438eba74eba81594d672fbc6a56/ACCESS-OM3/dev-MCW_100km_era_iaf.ipynb)
  (2026-09-29), "Added the 100k MCW notebook (#22)": the same commit `2c87c1f` and no module override;
  development versions of the packages (access.config.utils 0.5.dev3+g45c8354dc, access.profiling
  0.2.dev39+g4e244fb8b, experiment_generator 0.10.3.dev1+g93564c8e5); the same fastest layouts, timings and
  text. `ac39fbf` changed only the recorded package versions.

## Open questions

- The full-model time at 624 cores (11489.87 s) is longer than at 416 cores (11241.50 s); the notebook does not
  comment on it.
- How the cores could be shared better between MOM6, WW3 and the shared group is not explored beyond the
  fastest layout of each size (see [coupled load balance](../../../optimisation/coupled-load-balance.md)).
- The notebook calls the poorer scaling of CICE6 and WW3 "well known" without a reference or a table of
  component times.
- The commit is contained in the later tag `release-MCW_100km_era_iaf-1.0-beta` (2026-11-11); whether the
  release scales the same is not measured.
- Run-to-run variability is not measured (see [run-to-run variability](../../../methodology/run-to-run-variability.md)).

[nb]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-OM3/dev-MCW_100km_era_iaf.ipynb
