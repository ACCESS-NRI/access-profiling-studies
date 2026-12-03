---
summary: ACCESS-OM3 MC_25km_jra_ryf (dev) on 1 to 32 Sapphire Rapids nodes drops to 80% efficiency at 4 nodes and below 60% at 32; CICE6 limits scaling.
status: draft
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

## Question

How do the time-stepping run time, speedup and parallel efficiency of the [ACCESS-OM3](../../../models/access-om3.md)
MC 25km JRA RYF configuration change from 1 to 32 Sapphire Rapids nodes, taking the fastest partitioning of the
cores between the components at each size, and how do [MOM6](../../../components/mom6.md) and
[CICE6](../../../components/cice.md) scale within it ([cell 4][nb], [cell 13][nb])? ACCESS-NRI planned scaling
data for "MC_25km_jra_ryf configuration v2.0-beta" for the NCMAS 2027 applications
([5426/9](https://forum.access-hive.org.au/t/5426/9)), and announced this notebook as updated, replacing an
earlier one, on 2026-09-30 ([5426/10](https://forum.access-hive.org.au/t/5426/10)).

## Setup

Cells are numbered from 0, in the order of the [notebook][nb] at `ac39fbf`.

- **Packages** ([cell 1][nb]): access.config.utils 0.5, access.profiling 0.2, payu 1.3.6,
  experiment_generator 0.10.2, experiment_runner 0.3.2.
- **Configuration**: commit `29ccf11` (2026-09-23, "Cherry-pick commits from #1700 (#1722)") of the branch
  `dev-MC_25km_jra_ryf` of access-om3-configs ([cell 3][nb]). The notebook loads `access-om3/2026.05.004` from
  `/g/data/vk83/modules` ([cell 6][nb]), the module its config.yaml also loads
  ([config.yaml](https://github.com/ACCESS-NRI/access-om3-configs/blob/29ccf118e5bdc09a246d339ac64f330c5b2e9473/config.yaml#L18-L22)).
- **Other changes** ([cell 6][nb]): no `mem`, `postscript`, `collate` or `archive` key in config.yaml; the
  manifest's check of the executable off; ESMF's profiling summary on (`ESMF_RUNTIME_PROFILE: "on"`,
  `ESMF_RUNTIME_PROFILE_OUTPUT: "SUMMARY"`); in `MOM_input`, `AUTO_MASKTABLE = True` and no `MASKTABLE`,
  `LAYOUT` or `IO_LAYOUT`.
- **Components**: MOM6 ocean and CICE6 sea ice, coupled through the NUOPC coupler of ESMF; the atmosphere and
  runoff are forcings. The atmosphere, coupler, runoff and CICE6 share the same cores and run concurrently with
  MOM6 ([cell 13][nb]). The ocean, sea ice, atmosphere and runoff are all given the 1440 × 1152 grid
  ([cell 3][nb]).
- **Sizes**: 1, 2, 4, 8, 12, 16, 20, 26 and 32 nodes of 104 cores ([cell 5][nb]). Production runs use 26 nodes
  ([cell 13][nb]).
- **Allocation strategy** ([cell 5][nb]): MOM6 gets at least 85% of the cores and at least 9 times the cores of
  the shared group (CICE6, coupler, runoff, atmosphere), which gets at least 5%; the core counts of MOM6 and of
  the shared group are multiples of 15 from 12 nodes up, of 5 from 4 to 8 nodes, and of 2 below; CICE6
  subdomains have an aspect ratio of at most 1.5, 2.0 and 2.5 in the same three ranges; layouts that leave
  more than 1% of the cores unused are rejected. The search found 1, 4, 3, 4, 3, 2, 2, 6 and 5 layouts for the
  nine sizes.
- **Run length**: 2 months; the notebook sets `stop_n`/`restart_n` to 2 and `stop_option`/`restart_option` to
  `nmonths` in `nuopc.runconfig` ([cell 6][nb]).
- **Repeats**: one run per layout, access-profiling's default
  ([payu_manager.py](https://github.com/ACCESS-NRI/access-profiling/blob/v0.2/src/access/profiling/payu_manager.py#L52)).
- **Regions read**, all as `tmax` of the ESMF summary ([cell 11][nb], [cell 12][nb]): `[ensemble] RunPhase1` for
  the full model (it ranks the layouts and gives speedup and efficiency), `[OCN] RunPhase1` for MOM6 and
  `[ICE] RunPhase1` for CICE6. These are the time-stepping part of the run, without initialisation and
  finalisation; the per-component times also leave out the communication between components ([cell 13][nb]).
  Speedup and efficiency are relative to 1 node ([cell 13][nb]).
- **Date**: the notebook does not state when the runs were made. The `date` is that of the last commit that
  changed the notebook (`ac39fbf`, "Rerun all payu-based notebooks using latest releases of access-profiling and
  access-config-utils."); the experiments already existed then ("No new experiments to generate", [cell 6][nb]).

## Results

Fastest layout and time of each size ([cell 11][nb], [cell 12][nb]), in order of increasing cores
([manager.py](https://github.com/ACCESS-NRI/access-profiling/blob/v0.2/src/access/profiling/manager.py#L637-L639)):

| Total cores used | Fastest layout | `[ensemble] RunPhase1` (s) |
|---|---|---|
| 104 | `om3-layout_MC-25km_atm_10_cpl_10_ice_5x2_ocn_94_rof_10` | 41775.22 |
| 208 | `om3-layout_MC-25km_atm_20_cpl_20_ice_5x4_ocn_188_rof_20` | 23737.40 |
| 416 | `om3-layout_MC-25km_atm_40_cpl_40_ice_10x4_ocn_375_rof_40` | 12823.58 |
| 832 | `om3-layout_MC-25km_atm_80_cpl_80_ice_10x8_ocn_745_rof_80` | 6812.34 |
| 1248 | `om3-layout_MC-25km_atm_120_cpl_120_ice_12x10_ocn_1125_rof_120` | 4997.56 |
| 1664 | `om3-layout_MC-25km_atm_165_cpl_165_ice_15x11_ocn_1485_rof_165` | 3968.26 |
| 2080 | `om3-layout_MC-25km_atm_195_cpl_195_ice_15x13_ocn_1875_rof_195` | 3199.99 |
| 2704 | `om3-layout_MC-25km_atm_270_cpl_270_ice_15x18_ocn_2430_rof_270` | 2745.58 |
| 3328 | `om3-layout_MC-25km_atm_330_cpl_330_ice_22x15_ocn_2985_rof_330` | 2251.97 |

The per-component walltimes of the full model, MOM6 and CICE6 are only plotted, on log-log axes against the
cores of each component, without a table ([cell 12][nb];
[component scaling plot](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/scaling-studies.md)).
The notebook's reading ([cell 13][nb]): the parallel efficiency "quickly drops to 80% at 4 nodes and from there
it slowly drops to below 60% at 32 nodes"; production runs use 26 nodes, "with an efficiency of around 60%";
and "CICE6 does not scale when compared with MOM6, especially for low node counts".

## Summary

The notebook's own summary ([cell 14][nb]), for commit `29ccf11` with `access-om3/2026.05.004` on Sapphire
Rapids:

- Efficiency drops quickly to 80% at 4 nodes, then declines more gradually to below 60% at 32 nodes.
- Current production runs use 26 nodes, at roughly 60% parallel efficiency.
- CICE6 scales poorly compared to MOM6, especially at low node counts, and is a clear limiting factor. The
  analysis adds that this "is well known" ([cell 13][nb]).

Caveats: one run per layout of 2 months; only the whole-model time has a table. Findings drawn from this study
are listed under [ACCESS-OM3 findings](../../../INDEX.md#findings-access-om3).

## Revisions

- [`2108c21`](https://github.com/ACCESS-NRI/access-model-scaling/blob/2108c210e277242597d414d4c4a7a93e2d595bdf/ACCESS-OM3/dev-MC_25km_jra_ryf.ipynb)
  (2026-09-29), "OM3 25k ryf (#21)" ("Added the 25km scaling notebook, updated summary text and using "Total
  Runtime" for MOM6. Archive previous version of the notebook."): the same commit `29ccf11` and module
  `access-om3/2026.05.004`; development versions of the packages (access.config.utils 0.5.dev3+g45c8354dc,
  access.profiling 0.2.dev39+g4e244fb8b, experiment_generator 0.10.3.dev1+g93564c8e5); the same fastest
  layouts and timings. `ac39fbf` changed only the recorded package versions and execution counts.
- [`250a570`](https://github.com/ACCESS-NRI/access-model-scaling/blob/250a570cf8e979d7a7888ddb72e563b5b40e5bea/ACCESS-OM3/dev-MC_25km_jra_ryf.ipynb)
  (2025-11-20), "Renamed files and changed directory structure.": an earlier, different study, renamed here from
  `accessom3_global_25km.ipynb` (added in
  [`2710dc3`](https://github.com/ACCESS-NRI/access-model-scaling/blob/2710dc35890a3edd578cb55c501d942bc4850958/accessom3_global_25km.ipynb),
  2025-10-24, "Add a scaling report for access-om3 global 25km config"; changed in
  [`a1235d4`](https://github.com/ACCESS-NRI/access-model-scaling/blob/a1235d44165a4bc33d60449ec7f8fdaf4b695bdd/accessom3_global_25km.ipynb),
  2025-10-30, "Update accessom3 scaling reports - switch timestep metrics from median to mean (#11)"). It is kept
  unchanged as
  [`archived/ACCESS-OM3/dev-MC_25km_jra_ryf.ipynb`](https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/archived/ACCESS-OM3/dev-MC_25km_jra_ryf.ipynb).
  Its configuration was `dev-MC_25km_jra_ryf` at `8b4775e` (`8b4775e859be4baa996002497dc013b50b3d2ed0`), whose
  config.yaml loads `access-om3/2025.08.001`
  ([config.yaml](https://github.com/ACCESS-NRI/access-om3-configs/blob/8b4775e859be4baa996002497dc013b50b3d2ed0/config.yaml#L17-L22));
  15 layouts from 65 to 3094 cores, each run once for 3 model days from a restart, timed by ESMF tracing and
  [esmf-trace](../../../tools/esmf-trace.md) as the mean walltime per time step of `[OCN] RunPhase1` plus
  `[MED-TO-OCN] RunPhase1`. Its tables give a speedup of 40.921082 and an efficiency of 0.859687 at 3094 cores,
  relative to 65 cores.

## Open questions

- The forum announced scaling data for the v2.0-beta release ([5426/9](https://forum.access-hive.org.au/t/5426/9)),
  but the notebook runs a later commit of the development branch. The tag `release-MC_25km_jra_ryf-2.0-beta` is
  not an ancestor of `29ccf11`, and it loads `access-om3/2026.05.002`
  ([config.yaml](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/config.yaml#L18-L23)).
  How far these results hold for the release is not stated.
- The 2025 revision (3-day runs, mean time per step of the ocean and its coupling) and the current one (2-month
  runs, the whole ensemble's run phase) measure different things; the notebook does not compare them.
- The notebook calls CICE6's poorer scaling "well known" without a reference or a table of component times.
- Run-to-run variability is not measured (see [run-to-run variability](../../../methodology/run-to-run-variability.md)).

[nb]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-OM3/dev-MC_25km_jra_ryf.ipynb
