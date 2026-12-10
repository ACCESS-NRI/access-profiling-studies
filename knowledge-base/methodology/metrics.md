---
summary: The metrics of a profiling study, which access-profiling v0.3 gives, which it lacks and which main has added since, and how to read each. None is computed here.
tags: [scaling, cost, load-balance, timers]
---

# Metrics

Every derived metric, such as a cost in SU, simulated years per day (SYPD), a speedup or an efficiency, comes from
access-profiling, never from a notebook or a page here. A metric it lacks is a gap to report there
([AGENTS.md](../../AGENTS.md); [No claim without a source](../README.md#no-claim-without-a-source)). A page
states one only where its source states it, with the source's versions. The terms are defined in the
[glossary](../glossary.md). This page says which metrics v0.3 gives, and how to read them.

## What access-profiling v0.3 gives

| Metric | In v0.3 | Source |
|---|---|---|
| Time per region: `tmin`, `tmax`, `tavg`, `tmed`, `tstd`, `tfrac`, `count`, `pemin`, `pemax` | read from the logs | [metrics.py L109-L129](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/metrics.py#L109-L129), [logs-and-metrics.md L20-L38](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/logs-and-metrics.md?plain=1#L20-L38) |
| `grain`, `pelist_min`, `pelist_max` (FMS clocks); `pets`, `pes` (ESMF) | read from the logs | [log-formats.md L84-L96](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L84-L96) |
| [Speedup](../glossary.md#speedup) and [parallel efficiency](../glossary.md#parallel-efficiency) | computed from a time metric, `tmax` by default | [scaling.py L20-L63](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/scaling.py#L20-L63), [results.py L837-L842](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/results.py#L837-L842) |
| Imbalance over the PEs, `(max - min) / mean` | computed only for logs with a value for each PE, which no ACCESS log gives | [parser.py L170-L180, L217-L274](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/parser.py#L170-L274), [log-formats.md L98-L101](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L98-L101) |
| [SYPD](../glossary.md#sypd), cost in [SU](../glossary.md#su) of a run or per simulated year, core-hours | not computed | no code of the tag computes them; SU appears only as an abbreviation ([abbreviations.md L22](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/abbreviations.md?plain=1#L22)) |
| [Critical path](../glossary.md#critical-path) | not computed | as above |

After `v0.3`, `main` computes the cost of each experiment's job in SU, and per model year, and its model years per
day (SYPD), from the `tmax` of a region that the study names as the job (pull request 141, in no release as of
2026-12-08; [access-profiling](../tools/access-profiling.md#fixed-after-v03)). Core-hours and the critical path are
still not computed.

## Time per region

- Each PE adds up the time it spends in a region over all its calls, and the timer gives the minimum, maximum,
  mean, median and spread of those totals over the PEs that ran the region. Logs that record one time per region,
  such as Payu's and Cylc's, store it as `tmax`
  ([metrics.py L10-L23](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/metrics.py#L10-L23)).
- `tmax`, the slowest PE, is "the time the rest of the run had to wait for"; `tavg` tells "how much work a region
  does"; the difference between them "shows how unevenly the work is shared among the PEs"
  ([analysing-data.md L164-L169](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/analysing-data.md?plain=1#L164-L169)).
  Tables, plots and rankings use `tmax` unless told otherwise.
- Timers are usually inclusive: a region and the region it sits in count the same seconds, so regions are not
  added up ([results.py L1182-L1184](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/results.py#L1182-L1184)).
- A region that waits on a coupled component rather than works goes up as its own component gets more cores
  ([results.py L1186-L1189](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/results.py#L1186-L1189)).
  Which regions wait, and what each timer includes, is on [reading timers](reading-timers.md).

## Speedup and parallel efficiency

- **Relative to the smallest size.** $S(n) = T(n_0)/T(n)$ and $E(n) = S(n)\,n_0/n$, where $n_0$ is the smallest
  number of cores of the plot, or of each series
  ([scaling-studies.md L73-L77, L91-L94](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/scaling-studies.md?plain=1#L73-L94)).
  The same runs thus give other efficiencies in a study that starts at another size. Some studies start where the
  configuration first runs, such as ACCESS-AM3 at N512 from 576 cores, "the smallest number of nodes that can run the
  problem" ([n512e-1.0](../studies/access-model-scaling/ACCESS-AM3/release-n512e-1.0/nci_access_am3.md#setup)).
- **Against the cores of the whole job**, which is what the scheduler charged for. A component's curve in this plot
  shows how its time changes as the whole job grows, not how the component scales; the component scaling plot
  puts each region against its own component's cores instead
  ([scaling-studies.md L57-L59, L79-L82, L96-L121](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/scaling-studies.md?plain=1#L57-L121)).
- **One experiment per size.** `select_best_experiments` keeps, by default, the one with the smallest `tmax` in the
  region it is given, per number of CPUs occupied
  ([results.py L632-L655](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/results.py#L632-L655)).
  Where the layouts differ little and the timings vary as much from run to run, "the ranking does not mean much"
  ([best-layout.md L227-L229](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/best-layout.md?plain=1#L227-L229);
  [run-to-run variability](run-to-run-variability.md)).
- **Above 100%.** The N512 study reports "almost 120%" at 1248 cores, and the efficiency plot of the ice-shelf study
  has its 8- and 12-node points above the ideal line; neither notebook measures why
  ([n512e-1.0](../studies/access-model-scaling/ACCESS-AM3/release-n512e-1.0/nci_access_am3.md#summary);
  [panan4km_iceshelf](../studies/access-model-scaling/ACCESS-rOM3/panan4km_iceshelf.md#open-questions)).

## Load imbalance

As of v0.3, [load imbalance](../glossary.md#load-imbalance) is read by putting `tmax` beside `tavg` and `tmin` of
the same region, in access-profiling's tables
([analysing-data.md L164-L169](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/analysing-data.md?plain=1#L164-L169);
[analyse-study](../../skills/analyse-study/SKILL.md#2-read-the-results)). Its documentation computes `(tmax - tavg) / tavg` in the user's
own code ([analysing-data.md L173-L182](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/analysing-data.md?plain=1#L173-L182));
here that ratio is a metric to add to access-profiling, not a calculation for a notebook. CICE's statistics over
its blocks are not read, only those over its processes
([log-formats.md L23-L24](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L23-L24)).
ESMF flags imbalanced connectors itself ([reading timers](reading-timers.md#waiting)).

## Throughput and cost

SYPD, the cost in SU and core-hours are not in v0.3. When a source states one, quote it with its versions and
check what it counted:

- **The cores.** A job is charged for the cores it occupies, whole nodes included, not those its layout uses
  ([manager.py L614-L621](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/manager.py#L614-L621);
  [Gadi](../platforms/gadi.md#charging)), at the rate of its queue.
- **The time.** Payu's job file separates the setup, the model run, the archiving and the total
  ([log-formats.md L20-L23](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/log-formats.md?plain=1#L20-L23)),
  and a time-stepping region leaves out initialisation and finalisation
  ([reading timers](reading-timers.md#initialisation-and-finalisation)).
- **The configuration.** access-model-scaling gives no SU per model year, since it "can strongly depend on the actual
  configuration being used"
  ([README L29](https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/README.md?plain=1#L29)).
- **The model's own rates.** CMEPS writes a rate in years per day into `med.log`, which v0.3 does not parse
  ([CMEPS](../components/cmeps.md#timers)). Reading it is a parser to add to access-profiling
  ([package-runs](../../skills/package-runs/SKILL.md#2-check-that-access-profiling-can-read-them)).

## Gaps to report to access-profiling

As of v0.3: SYPD; the cost of a run and per simulated year in SU; core-hours; an imbalance metric for logs
that give only the minimum, mean and maximum; the spread of repeated runs, which its documentation computes in user
code ([run-to-run-variability.md L94-L121](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/run-to-run-variability.md?plain=1#L94-L121));
the critical path of a coupled run; and the parsers of `med.log`, the OASIS3-MCT timers and the libaccessom2
timers ([OASIS3-MCT](../components/oasis3-mct.md#timers); [libaccessom2](../components/libaccessom2.md#timers)).
Of these, `main` has since added SYPD and the cost in SU, which [access-profiling issue 136](https://github.com/ACCESS-NRI/access-profiling/issues/136)
asked for.

## Open questions

- Which release of access-profiling will first compute SYPD and costs in SU, which its `main` branch has done since
  2026-12-07.
- Why two studies show efficiencies above 100%: neither measures the cause.
- Which time a throughput or a cost should count for these models (the whole job, the model run, or the time
  stepping) is not settled by any source here. access-profiling leaves it to the study, which names the region
  whose `tmax` is the job; its user guide names Payu's `payu_total_duration_seconds`, "which runs from setting up the
  run to archiving it"
  ([scaling-studies.md L170-L172](https://github.com/ACCESS-NRI/access-profiling/blob/1a9260b3f64d2df49d77769ee8b144a53f067993/documentation/docs/pages/user-guide/scaling-studies.md?plain=1#L170-L172)).
