---
name: design-study
description: Designs a new profiling study of an ACCESS model, and writes its notebook and its study page. Use when someone wants to measure something about a model's performance (how it scales, the best layout for a budget, the effect of a setting, a flag or a build), or asks what to run to answer a performance question. Not for runs that already exist (use package-runs), nor for reading the results of a study (use analyse-study).
---

# Designing a study

A study answers one question with runs that people make on Gadi. Its design states the question, the versions,
the experiments, what to read in them and what they cost, before anything runs. Agents write the notebook and
the study page. People run the cells that act on the study.

## 1. The question

- One question per study, and the decision it informs: a layout, a configuration choice, a code change.
- Search the knowledge base first: `grep -i <terms> knowledge-base/INDEX.md`, then read the pages it lists. A
  study or a finding obtained with the same versions may answer the question already. One obtained with other
  versions tells you what to expect. Say which, citing the pages and their versions.

## 2. The configuration and the versions

- Choose the configuration: a release tag, or a commit of a `dev-` branch. Its `config.yaml` loads the model
  module, unless the study loads another through its control options.
- The page of the model in [models/](../../knowledge-base/models/) says how its versions are written. They go in
  `obtained_with` on the study page ([Versions](../../knowledge-base/README.md#versions)).

## 3. The kind of study and its experiments

- Choose the kind from the table of access-profiling's guide (`python -m access.profiling guide`): a scaling
  study, the best layout for a budget, a setting varied across the sizes, a comparison of configurations, or
  the variability from one run to the next.
- Read [study design](../../knowledge-base/methodology/study-design.md) for the sizes, the simulated period and
  the repeats, [reading timers](../../knowledge-base/methodology/reading-timers.md) for the regions, and
  [Gadi](../../knowledge-base/platforms/gadi.md#charging) for why sizes are whole nodes.

## 4. The size of the plan

Before anything is generated, state the number of experiments, the cores and walltime of each, and the
project they are charged to. Give their cost in SU only if access-profiling computes it, and otherwise say that it
does not ([metrics](../../knowledge-base/methodology/metrics.md)). The plan cell shows the experiments and
creates nothing: read it, and make the allocation strategy stricter if it plans more than the question needs.

## 5. The notebook and the page

1. Write `<Model>/<study>.ipynb` as access-profiling's guide lays it out: one decision per line, its cells in
   the guide's order, each with a Markdown cell before it, and `show_versions()` in the first.
2. Write the cells that act on the study (generate, run, add, archive, forget, delete), and do not run them. A
   person runs them. Run one only when a person asks you to run that cell, after stating the project and the
   size of the plan.
3. Write `knowledge-base/studies/<Model>/<study>.md` from
   [the template](../../knowledge-base/templates/study.md), with `progress: planned`, the versions it will use
   in `obtained_with`, and the notebook in `evidence`.
4. Say on the page whether the study will be revised with each release of the configuration. If so, each
   revision follows [revise-study](../revise-study/SKILL.md).
5. Run `python scripts/kb.py index` and `python scripts/kb.py check`, and fix what the check reports.

Once the runs have finished and a person has run the parsing cells, the study is analysed with
[analyse-study](../analyse-study/SKILL.md).

## Gotchas

- Compute no metric in the notebook. A metric that access-profiling lacks is a gap to report there, not a
  calculation to add here.
- The application of access-profiling changes the control for each layout. For ACCESS-OM3, it removes the
  `LAYOUT`, `IO_LAYOUT` and `MASKTABLE` that a control fixes in `MOM_input`. Printing the manager shows these
  changes: check that the study still measures what you meant.
- Name no experiment by its number, such as `exp-0003`: select experiments by a coordinate, as the guide says.
- Check that the access-profiling application of the model reads the regions the question needs.
