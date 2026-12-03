---
summary: Sharing the cores of a coupled ACCESS model among its components so that none waits long, through concurrency, the critical path and layouts; how waits show.
status: draft
models: [ACCESS-OM2, ACCESS-OM3, ACCESS-rOM3, ACCESS-ESM1.5, ACCESS-ESM1.6]
components: [MOM5, MOM6, CICE4, CICE5, CICE6, UM, WW3, CMEPS, CDEPS, OASIS3-MCT, libaccessom2, ESMF]
tags: [load-balance, coupling, layout, timers, scaling]
---

# Coupled load balance

## Concepts

- Coupled components exchange fields every [coupling interval](../glossary.md#coupling-interval). Components on cores
  of their own run side by side, and the slowest sets the pace; components that take turns on the same cores add up
  ([NUOPC_ResourceControl.tex L12](https://github.com/esmf-org/esmf/blob/v8.9.1/src/addon/NUOPC/doc/NUOPC_ResourceControl.tex#L12);
  [generate_figures.py L64](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/scripts/generate_figures.py#L64)).
  What the rest of the run waits for, and so what sets its run time, is the [critical path](../glossary.md#critical-path).
- Cores given to a component that the others do not wait for buy nothing, and can cost time if they come from the one
  they wait for ([reading timers](../methodology/reading-timers.md#the-critical-path-of-a-coupled-run)).
- **How to tell.** A component that finishes early waits in its receive, so its coupling timers grow as it gets more
  cores ([reading timers](../methodology/reading-timers.md#waiting)). The waits show in ESMF's connector regions
  ([CMEPS](../components/cmeps.md#timers)), MOM5's `oasis_recv` ([MOM5](../components/mom5.md#timers)), OASIS3-MCT's
  `grcv_00x` ([OASIS3-MCT](../components/oasis3-mct.md#timers)), the `waiting_ocn` and `waiting_atm` of CICE5's
  `auscom` driver ([CICE](../components/cice.md#timers)), and libaccessom2's `ocean_wait` and `ice_wait`
  ([libaccessom2](../components/libaccessom2.md#timers)). The ACCESS-OM3 studies' per-component times "exclude the
  communications between components" ([25 km cell 13][om3-25]).
- **Answers.** Moving cores between components changes each one's decomposition, and so may change answers
  ([domain decomposition](domain-decomposition.md)).
- The studies search layouts with access-profiling and [access-config-utils](../tools/access-config-utils.md): an
  allocation strategy bounds each component's share, and the best layout at each size is kept.

## In ACCESS models

**ACCESS-OM3 and ACCESS-rOM3** run one program. `PELAYOUT_attributes` in `nuopc.runconfig` gives each component
`<comp>_ntasks`, `_rootpe`, `_nthreads` and `_pestride`
([glossary](../glossary.md#ntasks-rootpe-nthreads-and-pestride)). The mediator, data atmosphere, sea ice and data
runoff share ranks from 0; the ocean, and the waves, have their own
([ACCESS-OM3](../models/access-om3.md#how-it-runs)). As of `release-MC_25km_jra_ryf-2.0-beta`
(`access-om3/2026.05.002`), 275 shared ranks and 2429 ocean ranks fill 26 nodes
([nuopc.runconfig L29-L55](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runconfig#L29-L55)).
On `dev-MC_25km_jra_ryf`, a mask table from "the updated masktable generation workflow" moved one rank to the ocean
(274 and 2430) on 2026-09-15
([c2636c0](https://github.com/ACCESS-NRI/access-om3-configs/commit/c2636c0726eaaff6e2024c06bd0826facc752eb1);
[1d26db1](https://github.com/ACCESS-NRI/access-om3-configs/commit/1d26db1af8f62289542583447ba2911949b849ad)).

- **The run sequence sets the concurrency.** "The order also impacts whether components run sequentially or in
  parallel": CICE and MOM on following lines of `nuopc.runseq`, on different processors, "run in parallel as these
  steps do not depend on each other"; running all ocean steps before the ice steps "will be very slow and resource
  inefficient and is for testing / debugging only"
  ([Overview.md L96-L97](https://github.com/ACCESS-NRI/access-om3-configs/blob/docs-2026.11.000/documentation/docs/pages/configurations/Overview.md#L96-L97)).
  On `dev-MC_25km_jra_ryf`, two changes moved `OCN` up to follow `MED -> OCN`, and `OCN -> MED` down to after the ice,
  runoff and atmosphere phases, "to improve overall performance without changing answers"
  ([e423edf](https://github.com/ACCESS-NRI/access-om3-configs/commit/e423edf34431346e9d663dd4ebe8fe7afef6b058),
  2025-05-23; [99f627e](https://github.com/ACCESS-NRI/access-om3-configs/commit/99f627ee5e5a7bfcf8bc2f86be56a2593a36e227),
  2025-06-05; both with `access-om3/2025.05.001`). They make the same changes as pull requests 577 and 590 to
  `dev-MC_100km_jra_ryf`, which loaded `access-om3/2025.01.2` at the head of 577
  ([config.yaml L49](https://github.com/ACCESS-NRI/access-om3-configs/blob/b7e4ab53b7bac8dccb905815725a28469869aed2/config.yaml#L49)).
  Both were made for issue 575: the sequence "is inherited from CESM but it doesn't fully exploit opportunities for
  concurrent execution across components in our configuration"
  ([575](https://github.com/ACCESS-NRI/access-om3-configs/issues/575)). With 577, the ocean starts "as soon as it
  receives fluxes instead of waiting for the ice and rof to finish", and "The `MED->OCN RunPhase1` (ie, the sequential
  phase) is reduced by ~13%, leading to an overall reduction of around 5% in the total run phase time"
  ([577](https://github.com/ACCESS-NRI/access-om3-configs/pull/577)). It does not say which configuration that test
  ran, nor how often; 590 gives no timings ([590](https://github.com/ACCESS-NRI/access-om3-configs/pull/590)).
  The message of `e423edf` cites 570, a pull request about restart reproducibility. The 25 km release has this order
  ([nuopc.runseq L9-L27](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runseq#L9-L27)).
  The mediator's history and restart phases come at the end of each step, before `med_phases_profile`, on the shared
  ranks ([L30-L32](https://github.com/ACCESS-NRI/access-om3-configs/blob/release-MC_25km_jra_ryf-2.0-beta/nuopc.runseq#L30-L32); see [I/O](io.md)).
- **What the studies searched and found.** Each Summary cell says which component limits scaling:

| Study, versions | Allocation (cell 5) | Summary (cell 14 or 15) |
|---|---|---|
| [25 km][s25] (`29ccf11`, `access-om3/2026.05.004`) | MOM6 "between 85% and 95% of the cores" and "at least 9 times more cores than the other components" | "CICE6 scales poorly compared to MOM6, especially at low node counts, and is a clear limiting factor" |
| [100 km][s100] (`7d4166c`, `access-om3/2026.05.004`) | MOM6 "between 85% and 95% of the cores available" | "CICE6 scales worse than MOM6 and is a clear limiting factor" |
| [MCW 100 km][smcw] (`2c87c1f`, `access-om3/2026.05.003`) | MOM6 at least 45%, WW3 at least 40%, the rest at least 5% | "CICE6 scales poorly even at low node counts, and WW3 scales well only up to 2 nodes ... with CICE6 dictating overall model performance" |
| [rOM3 4 km][srom3] (`b4372be`, `access-om3/pr189-19`) | MOM6 to the rest fixed at "the same ratio used in production runs (3900/1092)" | CICE6 "is the likely limiting factor at higher node counts" |

- At 8 km, a preliminary test reached 7495 MOM6 and 929 CICE6 cores, and "the limitation may be load balance between
  MOM6 and CICE6 rather than MOM6 iteself" ([5906/19](https://forum.access-hive.org.au/t/5906/19), 2026-09-09). Earlier
  minutes note "ongoing work to enable more concurrency between the coupler/mediator and major components"
  ([5906/7](https://forum.access-hive.org.au/t/5906/7)).
- At MCW 100 km, after the move to MOM6 `DT=3600 s` and WW3 `dtmax=1800 s`, an ESMF trace of a year on 2 nodes
  (24 shared, 96 MOM6 and 88 WW3 ranks) found MOM6 idle for about 419 ms and WW3 for about 251 ms "before the shared
  CICE6/DATM/MED path completes"; on 3 nodes (48, 144 and 120), WW3 for about 6 ms and MOM6 for 332 ms
  ([1381](https://github.com/ACCESS-NRI/access-om3-configs/issues/1381#issuecomment-5249717815), 2026-08-11). The
  comment does not state the commit or the module of the runs. `dev-MCW_100km_era_iaf` took the 2-node layout in
  [691ff4d](https://github.com/ACCESS-NRI/access-om3-configs/commit/691ff4da6cd043a22afe40428671514e4fd6c0a9)
  (2026-08-14, `access-om3/2026.05.003`).

**ACCESS-OM2** runs YATM, MOM5 and CICE5 as separate executables ([MPMD](../glossary.md#mpmd)), each with the
`ncpus` of its submodel in `config.yaml`. As of the `-4.1` releases (`access-om2/2026.08.001`): 1, 216 and 24 cores at
1° ([ACCESS-OM2](../models/access-om2.md#where-the-layout-is-set)); 1, 1456 and 361 at 0.25°
([config.yaml L42-L73](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-025deg_jra55_ryf-4.1/config.yaml#L42-L73));
1, 4358 and 722 at 0.1°
([config.yaml L43-L74](https://github.com/ACCESS-NRI/access-om2-configs/blob/release-01deg_jra55_ryf-4.1/config.yaml#L43-L74)).
No study here measures their balance.

**ACCESS-ESM1.5 and ACCESS-ESM1.6** run the UM, MOM5 and CICE as separate executables coupled by OASIS3-MCT, which
has no cores of its own. As of `release-piControl-2.1` (`access-esm1p6/2026.04.002`): 256, 240 and 12 cores on
`normalsr` ([config.yaml L38-L98](https://github.com/ACCESS-NRI/access-esm1.6-configs/blob/release-piControl-2.1/config.yaml#L38-L98)).

- The ESM1.6 study (`release-piControl-2.0`, `access-esm1p6/pr221-2`): "The three components run concurrently over
  the course of the experiment, with the atmosphere and ice cores responsible for exchanging data" ([cell 13][esm16]).
  It requires that "UM7 uses at least as many cores as MOM5", that "MOM5 uses at least 90% of the number of cores
  assigned to UM7", and 3 to 16 cores for CICE5 ([cell 5][esm16]). It scales near-ideally to 5 nodes; "The drop-off
  beyond 5 nodes is likely due to the serial fraction of the work (Amdahl's law) combined with communication overhead
  between components" ([cell 14][esm16]; [study](../studies/access-model-scaling/ACCESS-ESM1.6/piControl-2.0.md)).
- For ESM1.6 and ESM1.5, a forum author attributes the speedups so far "primarily" to "switching over to the
  sapphirerapids queue, and improving the load-balancing between the ocean and atmosphere"
  ([5565/2](https://forum.access-hive.org.au/t/5565/2)); the layouts are on [domain decomposition](domain-decomposition.md).
- The coupling periods of each pair of components are on [time stepping](time-stepping.md).

## Open questions

- Which side of each ACCESS-OM3 coupling step waits, and for how long, at the production layouts of 25 km and 8 km:
  an ESMF trace ([esmf-trace](../tools/esmf-trace.md)) would show it; the studies' per-component times do not.
- What the run-sequence changes `e423edf` and `99f627e` saved at 25 km: pull request 577 gives about 5% of the run
  phase without its configuration or repeats, and 590 no timings.
- Whether OpenMP threads in CICE6 would shorten the shared ranks' part of the step ([threading](threading.md)).
- How much of the ESM1.6 drop-off beyond 5 nodes is serial work and how much is coupling, as the study suggests.
- How the ACCESS-OM2 components balance at 0.25° and 0.1°: no study has measured it.

[om3-25]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-OM3/dev-MC_25km_jra_ryf.ipynb
[esm16]: https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-ESM1.6/piControl-2.0.ipynb
[s25]: ../studies/access-model-scaling/ACCESS-OM3/dev-MC_25km_jra_ryf.md
[s100]: ../studies/access-model-scaling/ACCESS-OM3/dev-MC_100km_jra_ryf.md
[smcw]: ../studies/access-model-scaling/ACCESS-OM3/dev-MCW_100km_era_iaf.md
[srom3]: ../studies/access-model-scaling/ACCESS-rOM3/panan4km_iceshelf.md
