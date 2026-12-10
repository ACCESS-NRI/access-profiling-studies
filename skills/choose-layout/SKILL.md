---
name: choose-layout
description: Recommends a parallel layout for an ACCESS model (the cores, threads and decomposition of each component) for a budget or a throughput, from the knowledge base and the model's constraints, and says what to measure when the evidence is not enough. Use when someone asks how many cores to give a model or a component, how to lay out a run, why a layout is slow, or how to use fewer SU. Not for running the study that measures layouts (use design-study).
---

# Choosing a layout

A layout gives each component its cores, threads and decomposition
([glossary](../../knowledge-base/glossary.md#layout)). The answer weighs what the knowledge base knows against
how close its versions are to the run at hand.

## 1. The run at hand

Establish the model, the configuration and its version, the queue, and the goal: a budget of cores, a
throughput, or the lowest cost for a given time.

## 2. What is known

- The page of the model in [models/](../../knowledge-base/models/): how its components run together, and the
  files and keys that set its layout.
- The pages of its components in [components/](../../knowledge-base/components/): their decompositions and
  constraints.
- Its findings, through the model's heading in [INDEX.md](../../knowledge-base/INDEX.md), and the studies they
  pin. Weigh each by how close its `obtained_with` is to the run at hand, and say so when they differ.
- [Gadi](../../knowledge-base/platforms/gadi.md#charging): a run over one node pays for whole nodes.
- [Coupled load balance](../../knowledge-base/optimisation/coupled-load-balance.md) and
  [domain decomposition](../../knowledge-base/optimisation/domain-decomposition.md).

## 3. The candidates

Enumerate the layouts that fit with access-config-utils' `iter_layouts`, which access-profiling's
applications call when they plan experiments. Keep those that fill whole nodes and meet the components'
constraints.

## 4. Decide or measure

- When the evidence for the same versions settles it, recommend the layout, with the files and keys to change,
  and cite the pages and their versions.
- When it does not, say what is uncertain, and design a study of the best layout for the budget with
  [design-study](../design-study/SKILL.md).
- Say whether the new layout keeps the answers of the model bit-for-bit, as far as
  [reproducibility](../../knowledge-base/methodology/reproducibility.md) knows, and how to check it.

## Working on a configuration

The configuration lives in another repository. Work from this one, and add the configuration's clone as a
working directory (in Claude Code, `--add-dir`). Never push to a configuration repository: a person proposes
the change there.

## Gotchas

- Within a budget, the cores one component gains, another loses, and the run may then wait for that one.
- A layout that the model accepts can still change its answers. Check
  [reproducibility](../../knowledge-base/methodology/reproducibility.md) before saying that it does not.
