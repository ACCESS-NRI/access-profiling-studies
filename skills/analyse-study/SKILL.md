---
name: analyse-study
description: Analyses a profiling study whose runs have finished, and writes its results and summary on its study page. Use when a study notebook has been run and parsed, when someone asks what a study shows, or after package-runs once the notebook has run. Not for designing a study (use design-study), nor for writing findings, which comes after (use record-knowledge).
---

# Analysing a study

The analysis reads what access-profiling reports and says what it means, for the versions the study ran with.
It computes nothing.

## 1. Check the runs

- Every experiment has finished: `manager.status()`, and the warnings of parsing.
- The runs simulate the same period, and ran with the versions on the study page: compare the output of
  `show_versions()` and the controls with `obtained_with`.
- A study with repeats reduces them as the guide says (`select_best_run`, `aggregate_runs` or `split_runs`),
  and its page says how ([run-to-run variability](../../knowledge-base/methodology/run-to-run-variability.md)).

## 2. Read the results

Read only the tables and plots of access-profiling: times by region, speedup and parallel efficiency, and the
minimum, mean and maximum over the PEs ([metrics](../../knowledge-base/methodology/metrics.md),
[reading timers](../../knowledge-base/methodology/reading-timers.md)).

- **The whole model first**, then each component, against the cores of the job and of the component.
- **The critical path**: which component the run waits for, at each size
  ([glossary](../../knowledge-base/glossary.md#critical-path)).
- **Imbalance**: where the maximum over the PEs stands well above the mean.
- **Where efficiency falls**, and which component it falls in first.

A metric the question needs and access-profiling lacks, such as a cost in SU, is reported to a person as a gap
of access-profiling, and listed under "Open questions". It is not computed here.

## 3. Compare

Read the pages of the same model and components in `knowledge-base/INDEX.md`. For each result, say whether
it agrees with them, and how their versions differ from the study's.

## 4. Write the page

- **Results**: what the tables and plots show, each number as the notebook shows it.
- **Summary**: the answer to the question in a few lines, with the versions it holds for, as the Summary cells
  of the access-model-scaling notebooks do.
- Set `progress: complete`, the `date` of the runs, and the `revision` that `python scripts/kb.py check`
  prints. Keep the notebook unchanged from then on: its revision is its SHA-256.
- Run `python scripts/kb.py index` and `python scripts/kb.py check`.

Then each claim worth keeping becomes a finding, in a commit of its own, with
[record-knowledge](../record-knowledge/SKILL.md).

## Gotchas

- Efficiency is relative to the smallest run of the study, not to one core. A study that starts large hides
  the losses below its smallest size.
- The time of a component that waits for another includes the wait. A flat curve can be waiting, not work.
- Keeping the fastest experiment of each size (`select_best_experiments`) hides the spread between runs.
