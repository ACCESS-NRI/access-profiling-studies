---
name: package-runs
description: Packages a suite of runs that a person already made as a study like any other, with a notebook that access-profiling reads them with and a study page. Use when someone offers existing runs (payu experiments or Rose suites) as evidence about the performance of an ACCESS model, or says "I ran this", "here are my runs" or "add my results". Not for designing new runs (use design-study), nor for knowledge that no runs support (use record-knowledge).
---

# Packaging existing runs

Runs that a person made are packaged as a study: a notebook of this repository that access-profiling reads
them with, and a study page. So they look the same as every other study, they are checked the same way, and
findings can pin them. The person runs the cells that act on the study.

## 1. The runs and their question

- Ask for the directories of the runs, the question or questions they answer, and who ran them. A broad suite
  becomes one study whose page states each question.
- Ask whether the person who ran them agrees to be named. Otherwise the page names their role.

## 2. Check that access-profiling can read them

Report every run that fails one of these, and leave it out. Write no parser: a log that access-profiling
cannot read is a gap to report there.

- Each run is a payu experiment, the directory with its `config.yaml` and the `archive` link payu creates, or a
  Rose suite.
- The runs have finished, and wrote the timers that the model's application reads
  ([reading timers](../../knowledge-base/methodology/reading-timers.md)). A run of ACCESS-OM3, for example,
  writes ESMF's profiling summary only if `ESMF_RUNTIME_PROFILE` was turned on, as the development branches of
  access-om3-configs do since November 2026 ([ESMF profiling](../../knowledge-base/tools/esmf-profiling.md)).
- They simulate the same period, with the same start and length, or their times cannot be compared.
- They all sit inside one directory, which becomes the working directory. A symbolic link to a run elsewhere is
  not accepted.

## 3. Read the versions from each run

access-profiling v0.3 records the versions of the experiments it generates, not of those it adds
([access-profiling issue 138](https://github.com/ACCESS-NRI/access-profiling/issues/138)). After v0.3, its `main`
also records what Payu or Rose recorded of each added run, in the history of the study file
([access-profiling](../../knowledge-base/tools/access-profiling.md#fixed-after-v03)). Either way, read them from the
runs, and check them against that history where it has them:

- For a payu run, the repository of its control directory (`git -C <run> remote get-url origin`) and the
  commit it started from. payu's run log, on by default, commits the changed configuration files as
  "<date>: Run <n>" as each run starts, though not all of them: MOM6's `MOM_input`, for one, is left out
  ([study design](../../knowledge-base/methodology/study-design.md#studies-of-existing-runs)). In
  `git -C <run> log`, the run started from the last such commit, or from the newest commit before its start if
  there is none. A change still uncommitted (`git -C <run> status --porcelain`) came after it, unless the run
  log was off (`runlog` in `config.yaml`) or the file is one it leaves out: then ask the person.
- Write the configuration as the newest commit of that history that the upstream repository holds, as a tag
  where it is one (`git -C <run> describe --tags --exact-match <commit>`), with a `note:` of what the run's own
  commits, or the uncommitted changes it ran with, change from it. The model version is the module that the
  run's `config.yaml` loads.
- For a Rose suite, the suite and its revision, and the UM version the suite states.
- Write them as `obtained_with` ([Versions](../../knowledge-base/README.md#versions)). Ask the person only for
  what the runs do not say, and write `unknown` for what nobody knows.

## 4. The notebook

Write `<Model>/<study>.ipynb` as the kind of study that access-profiling's guide calls "a comparison of
experiments that were run some other way" (`python -m access.profiling guide`):

1. The imports and `show_versions()`.
2. A Markdown table of the runs: their names, what differs between them, and their versions.
3. The manager, with the application of the model and no control: it then reads, plots and archives, and
   generates nothing.
4. One `add_experiment_from_directory` for each run, or `add_rose_experiment` for a Rose suite.
5. Parsing, the tables and the plots that answer the question.
6. Archiving, last, so that the logs are kept: a manager created later with the same archive directory finds
   the runs again.

Steps 4 and 6 act on the study: write them, and leave running them to the person.

## 5. The study page

Write `knowledge-base/studies/<Model>/<study>.md` from [the template](../../knowledge-base/templates/study.md):
`progress: running` until the notebook has run, `obtained_with` from step 3, and in `evidence` the notebook and
a `person:` entry for whoever ran the runs, with the date and `how: ran the packaged runs`. Then run
`python scripts/kb.py index` and `python scripts/kb.py check`.

Once the person has run the notebook, analyse it with [analyse-study](../analyse-study/SKILL.md).

## Gotchas

- An `unknown` version makes every finding drawn from the study `low` confidence. It is worth asking.
- Do not move, copy or delete the person's runs. If they are not inside one directory, ask the person to choose
  a working directory that holds them all.
- Parsing skips a run whose latest job failed or is still running, with a warning: read the warnings.
