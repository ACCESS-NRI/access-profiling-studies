---
summary: Which timers each ACCESS model writes and how to turn them on, and how to read their statistics over ranks, nesting, waits and the critical path.
tags: [timers, load-balance, coupling]
---

# Reading timers

access-profiling v0.3 lists the logs it reads for each model on its
[ACCESS models](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md)
page, and shows their formats on its
[log formats](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md)
page. The timers of each component are in the Timers section of its page in [components/](../components/). This
page says how to turn them on and how to read them.

## Which timers each model writes

| Model | Timers that access-profiling v0.3 reads | Turning them on |
|---|---|---|
| ACCESS-OM3, ACCESS-rOM3 | ESMF's summary ([CMEPS](../components/cmeps.md#timers)), MOM6's FMS clocks ([MOM6](../components/mom6.md#timers)), CICE6's timers ([CICE](../components/cice.md#timers)), Payu's job file ([L213-L222](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L213-L222)) | The summary needs `ESMF_RUNTIME_PROFILE=on` and `ESMF_RUNTIME_PROFILE_OUTPUT=SUMMARY`; none of the eight release tags, up to `release-MCW_100km_era_iaf-1.0-beta`, sets either, and access-profiling adds both to every study ([L210-L211](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L210-L211)). See [ESMF profiling](../tools/esmf-profiling.md). |
| ACCESS-OM2 | MOM5's FMS clocks, CICE5's timers, Payu's job file; "YATM writes no timers that this package reads" ([L154-L160](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L154-L160)) | As of the `-4.1` releases (`access-om2/2026.08.001`), libaccessom2's timers are off by default ([libaccessom2](../components/libaccessom2.md#timers)), and OASIS3-MCT's off ([OASIS3-MCT](../components/oasis3-mct.md#timers)); v0.3 reads neither. |
| ACCESS-ESM1.5, ACCESS-ESM1.6 | The UM's inclusive timers and total walltime, MOM5's FMS clocks, the sea ice's timers, Payu's job file ([L45-L51](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L45-L51), [L116-L122](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L116-L122)) | `release-piControl-2.1` and `release-preindustrial+concentrations-2.0` set the UM's `LTIMER=.TRUE.` ([UM](../components/um.md#timers)). |
| ACCESS-AM3, ACCESS-rAM3, ACCESS-CM3 | For each Cylc task, the UM's timers and total walltime in its log; the suite log and the task database ([L267-L272](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L267-L272); [cylc-rose-suites.md L370-L377](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/cylc-rose-suites.md?plain=1#L370-L377)) | The UM writes its timers with `ltimer` on ([um_suites.py L214-L215](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/um_suites.py#L214-L215)). The AM3 notebooks turn it on themselves ([n96e-3.0](../studies/access-model-scaling/ACCESS-AM3/release-n96e-3.0/nci_access_am3.md#setup)); the release's own setting is in the private access-am3-configs, which could not be read. |

## Statistics over the ranks

- Each PE adds up its time in a region over all its calls. The logs then give the minimum, the mean, the maximum
  and, for some, the median and the spread of those totals over the PEs that ran the region
  ([metrics.py L10-L23](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/metrics.py#L10-L23)).
  `pemin` and `pemax` name the PEs of the extremes. How to read `tmax` against `tavg` is on [metrics](metrics.md).
- ESMF's summary gives, for each region, the PETs and PEs that ran it, the count of each PET, or "MULTIPLE" when
  the PETs ran it a different number of times, and the mean, minimum and maximum over the PETs of their total time
  in it. With `ESMF_RUNTIME_PROFILE_PETLIST`, only the PETs listed are summarised
  ([Trace_usage.tex L154-L169](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/doc/Trace_usage.tex#L154-L169)).
- An FMS clock is kept on a list of PEs, given by `pelist_min` and `pelist_max`, and its statistics cover only
  those PEs (FMS [2025.03 mpp_comm_mpi.inc L222-L236](https://github.com/NOAA-GFDL/FMS/blob/2025.03/mpp/include/mpp_comm_mpi.inc#L222-L236);
  MOM5's, [2026.02.002 L251-L265](https://github.com/ACCESS-NRI/mom5/blob/2026.02.002/src/shared/mpp/include/mpp_comm_mpi.inc#L251-L265)).
  CICE gives statistics over its processes and over its blocks, of which access-profiling reads only those over
  processes ([log-formats.md L23-L24, L92-L94](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L23-L94)).

## Nested regions

- ESMF's regions are hierarchical: a sub-region, such as `[OCN] RunPhase1` under `[esm] RunPhase1`, "is entirely
  contained inside that region", and one name can appear in several places, each with its own statistics. Its
  "Total" includes the sub-regions, and its "Self" leaves them out
  ([Trace_usage.tex L72-L97](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/doc/Trace_usage.tex#L72-L97)).
  `[esm]` is the driver of ESMF's example. In ACCESS-OM3 the driver's region is `[ESM0001] RunPhase1`, under
  `[ensemble] RunPhase1`, the CMEPS driver naming itself `ESM` and its instance in 4 digits
  ([esmf_parser.py L9-L12](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/esmf_parser.py#L9-L12);
  [ensemble_driver.F90 L326](https://github.com/ACCESS-NRI/CMEPS/blob/2ebe617317e07700df8a2e96f2f79165a83c5a5a/cesm/driver/ensemble_driver.F90#L326)).
  access-profiling merges the places of one name into one region unless asked for `hierarchical=True`
  ([log-formats.md L109-L112](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L109-L112));
  in ACCESS-OM3, `[ATM-TO-MED] RunPhase1` "is found twice"
  ([esmf_parser.py L36-L37](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/esmf_parser.py#L36-L37)).
- The UM's summary is inclusive ([log-formats.md L14, L68](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L14-L68)),
  and CICE's timers overlap; only Dynamics, Advection and Column do not overlap one another
  ([CICE](../components/cice.md#timers)).
- So regions are compared side by side, never added up
  ([results.py L1182-L1184](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/results.py#L1182-L1184)).
- FMS cuts clock names to 32 characters, and a name that a log repeats gets `_2`, `_3` and so on
  ([log-formats.md L105-L106](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L105-L106);
  [logs-and-metrics.md L45-L46](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/logs-and-metrics.md?plain=1#L45-L46)).

## Waiting

- A region that receives from a coupled component goes up as its own component gets more cores: it finishes its
  own work sooner and waits longer for the others. MOM5's `oasis_recv` and ACCESS-OM3's couplers do this
  ([results.py L1186-L1189](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/results.py#L1186-L1189);
  [scaling.py L225-L227](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/scaling.py#L225-L227)).
- ESMF warns in its summary of each connector's run phase (a region with "-TO-" and "Run" in its name) whose
  maximum and minimum differ by more than 5% of the maximum of the region it sits in: "Large deviations between
  Connector times on different PETs are typically indicators of load imbalance in the system"
  ([ESMCI_Trace.C L860-L868, L893-L901](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/src/ESMCI_Trace.C#L860-L901)).
  The sample summary in access-profiling's ESMF parser, of a run of ocean, sea ice and mediator whose versions it
  does not state, has `[OCN-TO-MED] RunPhase1` from 0.17 s to 1673 s over 1664 PETs
  ([esmf_parser.py L8-L25](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/esmf_parser.py#L8-L25)).
- MOM5's `oasis_recv` and `oasis_send` are synchronised clocks ([MOM5](../components/mom5.md#timers)), and
  OASIS3-MCT's `grcv_00x` includes the waiting due to unbalanced components
  ([OASIS3-MCT](../components/oasis3-mct.md#timers)). FMS's `clock_flags = 'SYNC'` measures load balance more
  accurately but distorts the outer clocks ([MOM6](../components/mom6.md#timers)). ESMF can add the MPI calls to
  its profile, which "can also help to determine load imbalance"
  ([Trace_usage.tex L200-L206](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/doc/Trace_usage.tex#L200-L206)).

## Initialisation and finalisation

- ESMF times each component's initialise, run and finalise phases apart
  ([Trace_usage.tex L38-L70](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/doc/Trace_usage.tex#L38-L70)).
  The ACCESS-OM3 studies read `[ensemble] RunPhase1` and the components' `RunPhase1`: "the time-stepping part of
  the run, thus excluding initialisation and finalisation", and, for the components, "the communications between
  components" ([notebook, cell 13](https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/ACCESS-OM3/dev-MC_25km_jra_ryf.ipynb)).
- Payu's `payu_model_run_duration_seconds` is the time spent running the model, beside its setup and archiving
  ([log-formats.md L20-L23](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L20-L23)),
  so it holds the model's initialisation and finalisation
  ([payu 1.4.0 experiment.py L757-L770](https://github.com/payu-org/payu/blob/1.4.0/payu/experiment.py#L757-L770)); the ESM1.6 study ranks by it
  ([piControl-2.0](../studies/access-model-scaling/ACCESS-ESM1.6/piControl-2.0.md#setup)). The AM3 studies read
  the time of the `atmos_main` task, which "excludes any pre- and post-processing steps"
  ([n512e-1.0](../studies/access-model-scaling/ACCESS-AM3/release-n512e-1.0/nci_access_am3.md#setup)).
- A study page names the regions it reads ([study template](../templates/study.md)).

## The critical path of a coupled run

- Components on cores of their own run side by side, so the slowest sets the pace; components that take turns on
  the same cores add up ([critical path](../glossary.md#critical-path);
  [NUOPC_ResourceControl.tex L12](https://github.com/esmf-org/esmf/blob/v8.9.1/src/addon/NUOPC/doc/NUOPC_ResourceControl.tex#L12)). In ACCESS-OM3, the mediator, the data
  atmosphere, the sea ice and the data runoff take turns on shared cores, beside the ocean
  ([index.md L199-L201](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L199-L201)).
- Read the whole model first, then each part that runs side by side
  ([analyse-study](../../skills/analyse-study/SKILL.md#2-read-the-results)). Speeding up a part that the whole model does
  not wait for does not help: in access-profiling's synthetic example, giving the sea ice more cores makes it
  faster, "and yet the whole model gets slower", since the cores come from the ocean, "which the whole model waits
  for" ([best-layout.md L189-L191](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/best-layout.md?plain=1#L189-L191);
  [optimise-code](../../skills/optimise-code/SKILL.md#gotchas)).
- ESMF tracing (`ESMF_RUNTIME_TRACE=ON`, with a PET list, which ESMF
  recommends beyond 100 PETs) records when every phase starts and ends
  ([Trace_usage.tex L334-L375](https://github.com/esmf-org/esmf/blob/v8.9.1/src/Infrastructure/Trace/doc/Trace_usage.tex#L334-L375)),
  and [esmf-trace](../tools/esmf-trace.md) reads it. OASIS3-MCT 5.2 can write a timeline of its coupling events
  ([OASIS3-MCT](../components/oasis3-mct.md#timers)). access-profiling v0.3 reads neither
  ([log-formats.md L9-L18](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L9-L18)).

## Open questions

- What the timers cost: no source here measures the overhead of ESMF's profiling, the FMS clocks or the UM's timers.
  A reviewer reports that "ESMF Profiling has no measurable impact. ESMF trace has an performance impact (I want to
  say 10% but could be even more)" (reviewer of this knowledge base, 2026-12-07, [comment](https://github.com/ACCESS-NRI/access-profiling-studies/pull/2#discussion_r4821334039)).
- Whether the ACCESS-AM3 release turns the UM's timers on: access-am3-configs is private.
- Whether `LTIMER` is what turns on UM7's timer summary: the UM source was not checked, and a reviewer says it is
  ([UM](../components/um.md#timers)).
- How much of a component's `RunPhase1` in ACCESS-OM3 is waiting: the notebooks say these leave out the
  communication between components, but no source measures the waiting inside them.
- The OASIS3-MCT and libaccessom2 timers and CMEPS's `med.log` are not parsed by v0.3
  ([metrics](metrics.md#gaps-to-report-to-access-profiling)).
