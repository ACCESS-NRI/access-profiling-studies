---
summary: How to design a profiling study, from its question and versions to its sizes, simulated period, repeats, regions and the size of its plan.
tags: [scaling, layout, cost]
---

# Study design

A study answers one question about the performance of one configuration, in a notebook `<Model>/<study>.ipynb`
here or in another repository ([AGENTS.md](../../AGENTS.md)). access-profiling's
[user guide](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/index.md)
explains the mechanics. This page gives the choices behind a study, their pitfalls, and what the study page records.

## The question and the decision

- State the question and the decision it informs: a production layout, a build, a setting, or the scaling data of
  an allocation request ([design-study](../../skills/design-study/SKILL.md#1-the-question)). The ESM1.6 study asks
  how piControl scales from 1 to 8 nodes, data that ACCESS-NRI planned for the NCMAS 2027 applications
  ([piControl-2.0](../studies/access-model-scaling/ACCESS-ESM1.6/piControl-2.0.md#question)).
- Look for earlier answers first: `grep -i <term> knowledge-base/INDEX.md`, then the pages it lists
  ([design-study](../../skills/design-study/SKILL.md#1-the-question)). Compare their
  `obtained_with` with the versions at hand: what other versions show is evidence to weigh, not a fact about these
  ([Versions](../README.md#versions)). Two revisions of one notebook may not measure the same thing: the 2025
  revision of the 25 km study timed 3-day runs, the current one 2-month runs
  ([dev-MC_25km_jra_ryf](../studies/access-model-scaling/ACCESS-OM3/dev-MC_25km_jra_ryf.md#open-questions)).

## Versions

- The configuration is a release tag, or a commit of a `dev-` branch, and the model is the module its `config.yaml`
  loads ([design-study](../../skills/design-study/SKILL.md#2-the-configuration-and-the-versions)). Both go in `obtained_with` ([Versions](../README.md#versions)); each page in [models/](../models/) says
  how its versions are written.
- Another build is loaded through the control options, as in access-profiling's example
  `"modules": {"use": ["/g/data/vk83/modules"], "load": ["access-om3/2026.05.004"]}`
  ([experiments.md L61-L79](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/experiments.md?plain=1#L61-L79)).
  The module loaded is then the `model_version`. The ESM1.6 study loads a prerelease module, `access-esm1p6/pr221-2`,
  a test build of an unmerged pull request, without saying why ([piControl-2.0](../studies/access-model-scaling/ACCESS-ESM1.6/piControl-2.0.md#setup)).
- Another release or a fork keeps the application and changes the control, a `GitControlSource`
  ([experiments.md L95-L97](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/experiments.md?plain=1#L95-L97));
  a configuration that no preset describes is read with `from_control`
  ([ACCESS models L11-L17](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L11-L17)).
- Remove what suits only the release's size, such as its memory request
  ([experiments.md L77-L79](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/experiments.md?plain=1#L77-L79)),
  and do not repeat the changes the application makes itself, which printing the manager shows
  ([guide L26-L27](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/guide.md?plain=1#L26-L27)).

## The kind of study

| Question | Kind (access-profiling v0.3) | Planned with |
|---|---|---|
| How does the time fall with more cores? | [scaling study](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/scaling-studies.md) | `plan_scaling_experiments`, several sizes |
| How should a budget of cores be shared? | [best layout for a budget](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/best-layout.md) | `plan_scaling_experiments`, one size |
| What does a setting change, at each size? | [configuration choices](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/configuration-choices.md) | one plan per value, with `changes` and `labels` |
| Which configuration or build is faster? | [comparing experiments](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/comparing-experiments.md) | `plan_experiments`, or existing runs |
| How much do the timings vary? | [run-to-run variability](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/run-to-run-variability.md) | any of these, with `nruns` (Payu only) |

The kinds are those of the guide's table
([guide L29-L40](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/guide.md?plain=1#L29-L40)).
A choice that names a layout lets MOM6 choose its own decomposition unless `"PRESERVE"` keeps the control's, a CICE6
block size can also change how the ranks are arranged, and nothing checks a choice's changes against its layout
([configuration-choices.md L177-L184, L228-L231, L257-L261](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/configuration-choices.md?plain=1#L177-L261)).

## Sizes

- **Whole nodes.** Payu requests whole nodes, so a layout of 508 cores occupies 520 on Gadi, and the scaling plot
  counts the cores the job occupied, which is what it is charged for
  ([concepts L83-L87](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/index.md?plain=1#L83-L87);
  [manager.py L614-L621](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/manager.py#L614-L621)).
  Choose layouts that fill the nodes ([Gadi](../platforms/gadi.md#charging);
  [choose-layout](../../skills/choose-layout/SKILL.md#3-the-candidates)). Fractions of a node are allowed ([experiments.md L327-L328](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/experiments.md?plain=1#L327-L328)).
- **The range.** The smallest size is the smallest that runs
  ([analyse-study](../../skills/analyse-study/SKILL.md#gotchas)): the ice-shelf configuration needs 5 nodes for its
  memory ([panan4km_iceshelf](../studies/access-model-scaling/ACCESS-rOM3/panan4km_iceshelf.md#setup)). The
  25 km study spans 1 to 32 nodes, around the 26 of production
  ([dev-MC_25km_jra_ryf](../studies/access-model-scaling/ACCESS-OM3/dev-MC_25km_jra_ryf.md)). The queues' walltime
  limits shrink as jobs grow, which bounds what a large job can simulate ([Gadi](../platforms/gadi.md#queues)).
- **The baseline.** Speedup and efficiency are relative to the smallest size of the plot ([metrics](metrics.md)).
- **The layouts.** Every layout is a job: access-profiling's ESM1.6 example finds 810 over seven sizes. Count them
  before planning; `max_layouts` keeps the first found, not the best
  ([experiments.md L189-L240](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/experiments.md?plain=1#L189-L240)).

## The simulated period

- The same start and the same length in every experiment, or their times cannot be compared
  ([comparing-experiments.md L17-L18](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/comparing-experiments.md?plain=1#L17-L18)).
- The 2025 revision of the 25 km study ran 3 model days from
  second-year restart files, judged "sufficient to capture representative performance characteristics" after 288
  coupling steps ([archived notebook, cell 0](https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/archived/ACCESS-OM3/dev-MC_25km_jra_ryf.ipynb)).
  The current studies run from 6 hours (rAM3) to 1 year (ESM1.6, OM3 at 100 km), as their pages say.
- Initialisation and finalisation are left out of the time-stepping regions that the OM3 studies read, and are in
  the Payu model run time that the ESM1.6 study reads ([reading timers](reading-timers.md#initialisation-and-finalisation)).
  Say on the page which one the study reads ([study template](../templates/study.md)).
- The first run of a model is often unlike later ones, for example without sea ice yet. To time a later period,
  start every experiment from the restart files of a spin-up run, with `repeat` and `restart` in `config.yaml`
  ([payu.md L253-L271](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/payu.md?plain=1#L253-L271)).

## Repeats and regions

- Every study here so far ran each layout or size once, as each study page says, which caps its findings at
  `medium` ([Confidence](../README.md#confidence)). Repeats are asked for when the experiments first run
  ([payu.md L224-L231](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/payu.md?plain=1#L224-L231));
  see [run-to-run variability](run-to-run-variability.md).
- Choose the regions before the runs ([design-study](../../skills/design-study/SKILL.md#designing-a-study)), since
  some logs are written only when turned on: ACCESS-OM3's ESMF summary, which the application turns on itself
  ([ACCESS models L210-L217](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/access/index.md?plain=1#L210-L217)),
  or the UM's timers ([UM](../components/um.md#timers);
  [n96e-3.0](../studies/access-model-scaling/ACCESS-AM3/release-n96e-3.0/nci_access_am3.md#setup)). Rank layouts by a region that covers the whole run: a
  component's region gives the best layout for that component only
  ([best-layout.md L153-L157](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/best-layout.md?plain=1#L153-L157)).
  See [reading timers](reading-timers.md).

## The size of the plan

Before anything is generated, state to the person who will run it the number of experiments, the nodes, cores and
walltime of each, which the plan shows while creating nothing, the runs of each (`nruns`) and the NCI project
charged ([guide L97-L99](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/guide.md?plain=1#L97-L99);
[experiments.md L300-L336](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/experiments.md?plain=1#L300-L336);
[design-study](../../skills/design-study/SKILL.md#4-the-size-of-the-plan)).
Give a cost in SU only when access-profiling computes it, which v0.3 does not, and `main` does for jobs that have
run ([metrics](metrics.md)). A plan
with more experiments than the question needs calls for a stricter allocation strategy (the same lines of the guide).

## The notebook

- It follows access-profiling's guide, `python -m access.profiling guide`: one decision per line, the cells in its
  order, and `show_versions()` in the first
  ([guide.md](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/guide.md?plain=1#L8-L60)).
- An agent writes the cells that act on the study (generating, running, archiving, adding, forgetting, deleting),
  and a person runs them; planning, the status, parsing, the tables and the plots change nothing
  ([guide L187-L192](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/guide.md?plain=1#L187-L192);
  [AGENTS.md](../../AGENTS.md)).
- The manager keeps a record of each experiment, with the CPUs charged in its archived copy, and a study file with
  the package version, the control and the control options of each call
  ([managing-experiments.md L70-L102](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/managing-experiments.md?plain=1#L70-L102)).
- Say on the study page whether the study will be revised with each release
  ([design-study](../../skills/design-study/SKILL.md#5-the-notebook-and-the-page)), as access-model-scaling expects to
  do "when new versions of the models are available"
  ([README L25](https://github.com/ACCESS-NRI/access-model-scaling/blob/ac39fbfd3c2ffeecbd061847bcbd1c7b230d1b2f/README.md?plain=1#L25)).
  A revision updates the page in place ([Studies and their revisions](../README.md#studies-and-their-revisions)),
  as on [piControl-2.0](../studies/access-model-scaling/ACCESS-ESM1.6/piControl-2.0.md#revisions).

## Studies of existing runs

Runs made some other way are added with `add_experiment_from_directory`, or `add_rose_experiment` for a Rose suite
([comparing-experiments.md L56-L74, L117-L123](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/documentation/docs/pages/user-guide/comparing-experiments.md?plain=1#L56-L123)).
They are runs of one application, of the same period with the same start and length, finished, and all inside
the working directory, with no symbolic links (same page, L10-L18 and L65-L74). A person's runs are packaged as
a study with the `package-runs` task guide.

Their versions are read from the runs. payu keeps a run log, on by default: when a run starts, before the model
runs, it commits whichever of `config.yaml`, the configuration files its model driver lists and the manifests have
changed, as "<date>: Run <n>" (payu 1.4.0,
[runlog.py L34-L76](https://github.com/payu-org/payu/blob/1.4.0/payu/runlog.py#L34-L76);
[experiment.py L734-L736](https://github.com/payu-org/payu/blob/1.4.0/payu/experiment.py#L734-L736);
[git_utils.py L130-L150](https://github.com/payu-org/payu/blob/1.4.0/payu/git_utils.py#L130-L150)). The
configuration a run started from is thus in the history of its control directory, and a change to one of those
files that is still uncommitted was made after the last run began. For ACCESS-OM3, the driver lists `drv_in`,
`fd.yaml`, `nuopc.runconfig` and `nuopc.runseq`, and the files of the components it runs, such as `input.nml` and
`diag_table` for MOM6 and `ice_in` for CICE6, but not `MOM_input` or `MOM_override`, which the run log does not
record ([cesm_cmeps.py L43-L82, L92-L132](https://github.com/payu-org/payu/blob/1.4.0/payu/models/cesm_cmeps.py#L43-L132)).

## Open questions

- How long a run each configuration needs for representative timings: no source here compares run lengths of
  one configuration. A reviewer stresses it, "especially if there are time-consuming processes at the end, perhaps
  on an yearly cadence" (reviewer of this knowledge base, 2026-12-07, [comment](https://github.com/ACCESS-NRI/access-profiling-studies/pull/2#discussion_r4821454631)).
- What a plan costs in SU before it runs: access-profiling computes the cost of jobs that have run, from their time
  (`main`, after v0.3), not of a plan.
- How many layouts per size find the fastest: the ESM1.6 study kept the fastest of 1 to 47, with no stated
  criterion ([piControl-2.0](../studies/access-model-scaling/ACCESS-ESM1.6/piControl-2.0.md#setup)).
