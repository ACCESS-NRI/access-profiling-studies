---
summary: ACCESS-rOM3 Pan-Antarctic 4 km with ice shelves (dev) on 5 to 60 Sapphire Rapids nodes scales near-linearly to 24 nodes; about 70% efficiency at 60.
status: draft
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

## Question

How do the time-stepping run time, speedup and parallel efficiency of the [ACCESS-rOM3](../../../models/access-rom3.md)
MC 4km Pan-Antarctic configuration with ice shelves change from 5 to 60 Sapphire Rapids nodes, taking the fastest
partitioning of the cores between the components at each size, and how do [MOM6](../../../components/mom6.md)
and [CICE6](../../../components/cice.md) scale within it ([cell 4][nb], [cell 13][nb])? ACCESS-NRI listed this
configuration among those "still under active development" for which it planned scaling data for the NCMAS 2027
applications ([5426/9](https://forum.access-hive.org.au/t/5426/9)), and announced it as updated or replacing a
previous one on 2026-09-30 ([5426/10](https://forum.access-hive.org.au/t/5426/10)).

## Setup

Cells are numbered from 0, in the order of the [notebook][nb] at `ac39fbf`.

- **Packages** ([cell 1][nb]): access.config.utils 0.5, access.profiling 0.2, payu 1.3.6,
  experiment_generator 0.10.2, experiment_runner 0.3.2.
- **Configuration**: commit `b4372be` (2026-06-22, "payu archive: documentation of MOM6 run-time configuration")
  of the branch `access-rom3-panan4km-iceshelf` of the fork claireyung/access-om3-configs ([cell 0][nb],
  [cell 3][nb]). The notebook does not change the modules, so the model is the prerelease `access-om3/pr189-19`
  that its config.yaml loads from `/g/data/vk83/prerelease/modules`
  ([config.yaml](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/config.yaml#L83-L89)).
  That build was deployed on 2026-06-22 from
  [`1e97b1e`](https://github.com/ACCESS-NRI/ACCESS-OM3/commit/1e97b1e14d0fc877efb0a34a7801ebae55056adb), the head of
  ACCESS-OM3 pull request 189
  ([comment](https://github.com/ACCESS-NRI/ACCESS-OM3/pull/189#issuecomment-4766508825)). It builds MOM6 from the
  `dev/gfdl+access+isf` branch of ACCESS-NRI/MOM6: NOAA-GFDL/MOM6 `dev/gfdl` at `3d479de`, with the ACCESS changes of
  the `2026.05` branch and the ice-shelf changes ([189](https://github.com/ACCESS-NRI/ACCESS-OM3/pull/189)). Its
  `spack.yaml` differs from that of `access-om3/2026.05.002`, with the same access-spack-packages `2026.06.000`, only
  in that MOM6, in adding `-O3 -flto` to the compiler flags, and in adding link flags with `-O3 -flto -fuse-ld=lld`
  ([spack.yaml L16-L83](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/1e97b1e14d0fc877efb0a34a7801ebae55056adb/spack.yaml#L16-L83);
  [versions.json](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/1e97b1e14d0fc877efb0a34a7801ebae55056adb/config/versions.json);
  [compiler flags](../../../optimisation/compiler-flags.md)). The pull request was closed unmerged on 2026-11-30.
  The configuration asks for 4992 cores of the `normalsr` queue
  ([config.yaml](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/config.yaml#L23-L24)).
  The notebook removes `project`, `postscript`, `collate` and `mem`, turns off Payu's metadata and turns on ESMF's
  profiling summary. In MOM_input it sets `AUTO_MASKTABLE` to `True` and removes `LAYOUT`, `IO_LAYOUT` and
  `MASKTABLE` ([cell 6][nb]), which the configuration sets to `110,55`, `10,5` and `"mask_table.2232.110x55"`
  ([MOM_input](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/MOM_input#L733-L742)).
- **Components**: MOM6 ocean and CICE6 sea ice, coupled through the NUOPC coupler of ESMF; the atmosphere and
  runoff are forcings. The atmosphere, coupler, runoff and CICE6 share the same cores and run concurrently with
  MOM6 ([cell 13][nb]). The ocean, sea ice, atmosphere and runoff are all given the 4320 × 1442 grid
  ([cell 3][nb]).
- **Sizes**: 5, 8, 12, 24, 36, 48 and 60 nodes of 104 cores ([cell 5][nb]). "The memory requirements for this
  configuration are quite large and the minimum number of nodes were this configuration runs successfully is 5
  nodes" ([cell 4][nb]). Production runs use 48 nodes ([cell 13][nb]).
- **Allocation strategy** ([cell 5][nb]): the cores are split between MOM6 and the shared group (CICE6, coupler,
  runoff, atmosphere) in the ratio 3900 to 1092, "the same ratio used in production runs". Up to 12 nodes, CICE6
  subdomains have an aspect ratio (longest over shortest side) of at most 2.5
  ([parallel_constraints.py](https://github.com/ACCESS-NRI/access-config-utils/blob/v0.5/src/access/config/parallel_constraints.py#L373-L400))
  and layouts that leave more than 3% of the cores unused are rejected; above 12 nodes, the limits are 1.5 and
  1%. The search found 3, 1, 4, 2, 1, 1 and 1 layouts for the
  seven sizes. Each job asks for `min(3 * 48 / nodes, 48)` hours of walltime ([cell 6][nb]).
- **Run length**: the notebook does not change it; the configuration runs 10 days (`stop_n = 10`,
  `stop_option = ndays` in
  [nuopc.runconfig](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/nuopc.runconfig#L279-L280)).
- **Repeats**: one run per layout, access-profiling's default
  ([payu_manager.py](https://github.com/ACCESS-NRI/access-profiling/blob/v0.2/src/access/profiling/payu_manager.py#L52)).
- **Regions read**, all as `tmax` of the ESMF summary ([cell 11][nb], [cell 12][nb]): `[ensemble] RunPhase1` for
  the full model (it ranks the layouts and gives speedup and efficiency), `[OCN] RunPhase1` for MOM6 and
  `[ICE] RunPhase1` for CICE6. These are the time-stepping part of the run, without initialisation and
  finalisation; the per-component times also leave out the communication between components ([cell 13][nb]).
  Speedup and efficiency are relative to 5 nodes ([cell 13][nb]).
- **Date**: the notebook does not state when the runs were made. The `date` is that of the last commit that
  changed the notebook (`ac39fbf`, "Rerun all payu-based notebooks using latest releases of access-profiling and
  access-config-utils."); the experiments already existed then ("No new experiments to generate", [cell 6][nb]).

## Results

Fastest layout and time of each size ([cell 11][nb], [cell 12][nb]), in order of increasing cores
([manager.py](https://github.com/ACCESS-NRI/access-profiling/blob/v0.2/src/access/profiling/manager.py#L637-L639)):

| Total cores used | Fastest layout | `[ensemble] RunPhase1` (s) |
|---|---|---|
| 520 | `om3-layout_panan4km-iceshelf_atm_112_cpl_112_ice_28x4_ocn_400_rof_112` | 59884.63 |
| 832 | `om3-layout_panan4km-iceshelf_atm_182_cpl_182_ice_26x7_ocn_650_rof_182` | 34551.78 |
| 1248 | `om3-layout_panan4km-iceshelf_atm_273_cpl_273_ice_39x7_ocn_975_rof_273` | 23799.25 |
| 2496 | `om3-layout_panan4km-iceshelf_atm_546_cpl_546_ice_42x13_ocn_1950_rof_546` | 12447.06 |
| 3744 | `om3-layout_panan4km-iceshelf_atm_812_cpl_812_ice_58x14_ocn_2900_rof_812` | 9291.05 |
| 4992 | `om3-layout_panan4km-iceshelf_atm_1092_cpl_1092_ice_52x21_ocn_3900_rof_1092` | 7770.51 |
| 6240 | `om3-layout_panan4km-iceshelf_atm_1365_cpl_1365_ice_65x21_ocn_4875_rof_1365` | 7008.10 |

The per-component walltimes of the full model, MOM6 and CICE6 are only plotted, on log-log axes against their
own cores, without a table ([cell 12][nb]). The notebook's reading ([cell 13][nb]): "the ACCESS-rOM3 model
manages to keep an almost linear scaling up to 24 nodes. After that, the efficiency starts dropping, reaching
around 70% for 60 nodes"; production runs use 48 nodes, "where the efficiency is at around 80%"; and "CICE6 does
not scale as well as MOM6, which is well known, and is likely the scaling bottleneck".

## Summary

The notebook's own summary ([cell 14][nb]), for commit `b4372be` of the fork with `access-om3/pr189-19` on
Sapphire Rapids:

- Near-linear scaling up to 24 nodes, with efficiency dropping to around 70% at 60 nodes.
- Current production runs use 48 nodes, at roughly 80% parallel efficiency.
- CICE6 scales worse than MOM6, "as is well known", and is the likely limiting factor at higher node counts.

Caveats: one run per layout; the reference is 5 nodes, the smallest size that runs, not 1 node; the
configuration is still under development, on a fork. Findings drawn from this study are listed under
[ACCESS-rOM3 findings](../../../INDEX.md#findings-access-rom3).

## Revisions

- [`1e52e7b`](https://github.com/ACCESS-NRI/access-model-scaling/blob/1e52e7b96fb77252e94c5d2be9b7818ddea2653a/ACCESS-rOM3/panan4km_iceshelf.ipynb)
  (2026-09-29), "Add Pan-Antarctic 4km configuration with ice-shelves for ACCESS-rOM3 (#23)" ("Add Pan-Antarctic
  4km configuration with ice-shelves for ACCESS-rOM3. Archive notebook for previous Pan-Antarctic
  configuration."): the same commit `b4372be` and no module override; development versions of the packages
  (access.config.utils 0.5.dev3+g45c8354dc, access.profiling 0.2.dev39+g4e244fb8b, experiment_generator
  0.10.3.dev1+g93564c8e5); the same fastest layouts, timings and text. `ac39fbf` changed only the recorded
  package versions.
- The same commit moved the notebook of the previous Pan-Antarctic configuration from
  `ACCESS-OM3/dev-MC_4km_jra_ryf+regionalpanan.ipynb` to
  [`archived/ACCESS-rOM3/dev-MC_4km_jra_ryf+regionalpanan.ipynb`](https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/archived/ACCESS-rOM3/dev-MC_4km_jra_ryf+regionalpanan.ipynb).
  It is a different configuration, listed at the repository's launch as "ACCESS-OM3 Pan-Antarctic 4km"
  ([5426/1](https://forum.access-hive.org.au/t/5426/1)), and has no page here.

## Open questions

- The notebook keeps the ratio of MOM6 to the other components "used in production runs" (3900 to 1092), and
  sets `AUTO_MASKTABLE`. The configuration instead gives MOM6 3818 tasks next to 1092 for the others, with a
  fixed layout and mask table
  ([nuopc.runconfig](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/nuopc.runconfig#L30-L52),
  [MOM_input](https://github.com/claireyung/access-om3-configs/blob/b4372bea8f614b57a82e4cbcb427a2f71f2d39e6/MOM_input#L740-L742)).
  Whether the production layout runs as fast as the 48-node layout tested here is not measured.
- The efficiency plot of [cell 12][nb] shows the 8- and 12-node points above the ideal line; the text does not
  comment on them.
- The notebook names CICE6 only as the "likely" bottleneck, calls this "well known" without a reference, and
  gives no table of component times.
- How the results carry over to a release of the configuration is not known: it is still under development
  ([5426/9](https://forum.access-hive.org.au/t/5426/9)).
- Run-to-run variability is not measured (see [run-to-run variability](../../../methodology/run-to-run-variability.md)).

[nb]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-rOM3/panan4km_iceshelf.ipynb
