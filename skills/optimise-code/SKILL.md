---
name: optimise-code
description: Improves the performance of the code of an ACCESS model or component, from profiling evidence to a measured, checked and recorded change. Use when someone wants to make a model or component faster, asks where its time goes and what to change in the code or the build, or proposes a code or compiler-flag change for performance. Not for changing a layout only (use choose-layout).
---

# Optimising code

Code is changed where the evidence says the time goes, the change keeps the answers of the model, and its
effect is measured like any other study.

## 1. Evidence first

- Find what the knowledge base knows of the component: its page in
  [components/](../../knowledge-base/components/), the findings under its model in
  [INDEX.md](../../knowledge-base/INDEX.md), and the studies they pin, preferring those obtained with the
  versions at hand.
- Without a profile of the versions at hand that shows where the time goes, get one first, with
  [design-study](../design-study/SKILL.md).

## 2. The source and the build

The page of the component says where its source is, upstream and in ACCESS-NRI's fork, and how to find the
version built into each model. Read the source and the build at that version. Work from this repository, and
add the clones as working directories (in Claude Code, `--add-dir`).

## 3. The order of the work

Try, in this order: avoiding work that is not needed, then communication, then memory access, then
vectorisation, and compiler flags last. The pages of [optimisation/](../../knowledge-base/optimisation/) cover
each kind, with what is known of it in ACCESS models.

## 4. Keep the answers

A change keeps the answers bit-for-bit, checked with model-config-tests, or its change of answers is
documented and agreed with the people who maintain the component
([reproducibility](../../knowledge-base/methodology/reproducibility.md)).

## 5. Measure

Compare the build before and after on the same configuration, with repeated runs
([run-to-run variability](../../knowledge-base/methodology/run-to-run-variability.md)): a study of
experiments run some other way, written with [package-runs](../package-runs/SKILL.md) when the runs already
exist, or with [design-study](../design-study/SKILL.md).

## 6. Upstream and record

Propose the change to the component's repository, through a person: never push to a model's or a
configuration's repository yourself. Record what the study shows with
[record-knowledge](../record-knowledge/SKILL.md), whether or not the change is merged.

## Gotchas

- A faster component does not make a faster run unless it is on the critical path
  ([glossary](../../knowledge-base/glossary.md#critical-path)).
- Compiler flags can change answers: see [compiler flags](../../knowledge-base/optimisation/compiler-flags.md).
