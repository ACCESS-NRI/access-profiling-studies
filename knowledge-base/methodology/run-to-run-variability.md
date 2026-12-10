---
summary: Why the same run takes different times, how to repeat runs and reduce them, how to report and compare them, and which differences are worth acting on.
tags: [run-to-run-variability]
---

# Run-to-run variability

"If you run the same experiment twice, it rarely takes exactly the same time. The job may land on different
nodes, and the load on the file systems and on the network changes all the time"
([access-profiling v0.3, run-to-run-variability.md L3-L5](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/run-to-run-variability.md?plain=1#L3-L5)).
That page shows how to repeat runs, reduce them and compare them. This one adds why it matters to the studies here,
the pitfalls, and what a study page records.

## Why it matters

- A difference between two experiments that is not larger than the difference between two runs of one experiment
  "does not tell you anything"
  ([comparing-experiments.md L125-L127](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/comparing-experiments.md?plain=1#L125-L127)).
  If layouts differ little and the timings change as much from one run to the next, "the ranking does not mean
  much" ([best-layout.md L227-L229](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/best-layout.md?plain=1#L227-L229)).
- No study here has measured it: each ran every layout or size once, and lists the variability among its open
  questions, as [piControl-2.0](../studies/access-model-scaling/ACCESS-ESM1.6/piControl-2.0.md#open-questions) and
  [dev-MC_25km_jra_ryf](../studies/access-model-scaling/ACCESS-OM3/dev-MC_25km_jra_ryf.md#open-questions) do.
- A finding from one study without repeated runs is therefore at most `medium`; `high` needs repeated runs, or
  several studies that agree ([Confidence](../README.md#confidence)).

## Repeating runs

- **Ask at the first run.** With Payu, `run_experiments(nruns=3)` runs each experiment three times. A later call
  skips the experiments that have run, so repeats cannot be added afterwards, and the study costs three times as
  much ([run-to-run-variability.md L18-L25](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/run-to-run-variability.md?plain=1#L18-L25);
  [payu.md L224-L231](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/payu.md?plain=1#L224-L231)).
- **The same simulation, or consecutive periods.** By default each run continues from the restart files of the one
  before, so the runs "are not exactly the same simulation". With `repeat: True` in `config.yaml`, every run starts
  from the same initial conditions. It is set when the study is first generated, and Payu refuses it if there are
  archived restart files
  ([payu.md L233-L251](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/payu.md?plain=1#L233-L251)).
  To time a later period of the simulation, every repeat starts from the restart files of a spin-up run
  ([L253-L271](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/payu.md?plain=1#L253-L271)).
- **Rose suites** run once each. Repeats are copies of the suite, made by hand and added as experiments of their own
  ([run-to-run-variability.md L158-L164](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/run-to-run-variability.md?plain=1#L158-L164)).
- **Repeats that are run must be read.** The archived ESM1.6 notebook ran each layout three times with
  `repeat: True` (cells 7 and 13), but the access-profiling of the time read "the first one found" of the Payu
  records of each experiment (output of cell 15)
  ([archived notebook](https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/archived/ACCESS-ESM1.6/dev-preindustrial+concentrations.ipynb)).
  In v0.3, the runs are a `run` dimension of the data, and the tables, the plots and `select_best_experiments`
  refuse data that still has it
  ([run-to-run-variability.md L27-L62](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/run-to-run-variability.md?plain=1#L27-L62)).

## How many repeats

access-profiling's guide and its example use three
([guide L40](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/guide.md?plain=1#L40);
[run-to-run-variability.md L16-L20](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/run-to-run-variability.md?plain=1#L16-L20)).
No source here gives a statistical reason for three or any other number.

## Reducing and reporting the runs

- `select_best_run(by=region)` keeps the run in which the region was fastest, the same run for every log, so "a run
  that really happened". `aggregate_runs` takes the minimum, maximum, mean or median of each region on its own, so
  its values may come from different runs: the minimum estimates "the best timings you can get", the maximum "the
  worst ones", and the mean or the median "the typical ones". `split_runs` makes each run an experiment of its own,
  to compare the runs in tables and bar charts
  ([run-to-run-variability.md L64-L92, L123-L156](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/run-to-run-variability.md?plain=1#L64-L156)).
- Layouts can be ranked by their fastest or by their typical run
  ([best-layout.md L227-L229](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/best-layout.md?plain=1#L227-L229)):
  choose the reduction that matches the decision, and say which on the page
  ([analyse-study](../../skills/analyse-study/SKILL.md#1-check-the-runs)).
- access-profiling's documentation computes the spread, `(max - min) / min`, in the user's own code
  ([L43-L55, L94-L121](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/run-to-run-variability.md?plain=1#L43-L121)).
  Here, a notebook shows the tables of `aggregate_runs("min")` and `aggregate_runs("max")` side by side, and the
  ratio is a metric to add to access-profiling ([metrics](metrics.md#gaps-to-report-to-access-profiling);
  [design-study](../../skills/design-study/SKILL.md#gotchas)).
- The study page records the runs of each experiment; whether they repeat one simulation or continue it; where they
  start (cold, or from which restart files); and which reduction the results use
  ([study template](../templates/study.md); [analyse-study](../../skills/analyse-study/SKILL.md#1-check-the-runs)).

## Which differences are worth acting on

- Only a difference larger than the run-to-run variability of the experiments compared
  ([comparing-experiments.md L125-L127](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/comparing-experiments.md?plain=1#L125-L127)).
  With repeats, the fastest and the slowest run of each experiment show whether two experiments overlap
  ([run-to-run-variability.md L94-L104](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/run-to-run-variability.md?plain=1#L94-L104)).
- No source here gives a threshold, or the size of the variability of an ACCESS model on Gadi.

## Open questions

- How large the run-to-run variability of each ACCESS model is on Gadi, at the sizes in use: no study here
  measures it.
- How many repeats give a stable ranking of layouts: no source here says.
- Whether the variability can first be measured on a few experiments, as a study of that kind, before a whole study
  is repeated: no source here says.
- How much each cause that access-profiling names (the nodes a job lands on, the load on the file systems and on
  the network) contributes: not measured.
- How much the first run of a cold start differs from later runs for these models: access-profiling says only that
  it "is often not like the ones that follow"
  ([payu.md L253](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/payu.md?plain=1#L253)).
