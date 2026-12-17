---
summary: access-config-utils (v0.7.1) edits ACCESS configuration files round-trip, and searches a model's parallel layouts under allocation strategies and constraints.
models: []
tags: [layout, decomposition, threading]
---

# access-config-utils

access-config-utils is ACCESS-NRI's Python package "for working with the configurations of the climate models
developed at ACCESS-NRI". "It has two parts, which you can use independently of each other: parsers for
configuration files, and a search for parallelisation layouts"
([README L5-L9](https://github.com/ACCESS-NRI/access-config-utils/blob/v0.7.1/README.md?plain=1#L5-L9)). Its documentation is
at access-config-utils.readthedocs.io; this page links its sources at `v0.7.1`, under
[documentation/docs/pages](https://github.com/ACCESS-NRI/access-config-utils/tree/v0.7.1/documentation/docs/pages).
It is imported as `access.config`.

## What it does

As of `v0.7.1` (commit `674d64a`, 2026-12-03):

- **Round-trip parsers.** There is a parser for Fortran namelists, MOM6's `MOM_input`, `nuopc.runconfig`,
  `nuopc.runseq`, FMS field tables, Rose configurations, YAML and JSON. Each has `load` and `save` for files, and
  `parse` and `str` for text ([reading and writing L3-L21](https://github.com/ACCESS-NRI/access-config-utils/blob/v0.7.1/documentation/docs/pages/user-guide/reading-and-writing.md?plain=1#L3-L21)).
  A configuration is edited like a Python dict. With the parsers built on a grammar, all but those of YAML and JSON,
  "Everything that you do not touch is reproduced exactly, including the comments, the blank lines and the
  spacing", and a value the format cannot express raises `UnsupportedEntryError` rather than being written
  ([README L60-L68, L92-L133](https://github.com/ACCESS-NRI/access-config-utils/blob/v0.7.1/README.md?plain=1#L60-L133);
  [reading and writing L19-L21](https://github.com/ACCESS-NRI/access-config-utils/blob/v0.7.1/documentation/docs/pages/user-guide/reading-and-writing.md?plain=1#L19-L21);
  [YAML and JSON L3-L11](https://github.com/ACCESS-NRI/access-config-utils/blob/v0.7.1/documentation/docs/pages/user-guide/formats/yaml-json.md?plain=1#L3-L11)).
- **The component tree.** A model is a tree of `ParallelComponent`s: a leaf does the work, over an optional
  `Domain`, and a parent hands its cores to its sub-components. A leaf runs its cores as MPI ranks with one or more
  OpenMP threads each
  ([components L12-L40](https://github.com/ACCESS-NRI/access-config-utils/blob/v0.7.1/documentation/docs/pages/user-guide/layouts/components.md?plain=1#L12-L40)).
  A parent either partitions its cores, or makes its sub-components share them and run on them in turn, "as the
  components driven by NUOPC in ACCESS-OM3 do"; a sub-component's `core_offset` is ESMF's `rootpe`
  ([L141-L150](https://github.com/ACCESS-NRI/access-config-utils/blob/v0.7.1/documentation/docs/pages/user-guide/layouts/components.md?plain=1#L141-L150)).
- **`iter_layouts`.** `iter_layouts(component, total_cores, *, allocations=None)` "gives the root `component` all the
  `total_cores`, divides them down the tree as `allocations` says, and yields every parallelisation layout that
  satisfies the constraints, one at a time"
  ([searching L3-L12](https://github.com/ACCESS-NRI/access-config-utils/blob/v0.7.1/documentation/docs/pages/user-guide/layouts/searching.md?plain=1#L3-L12)).
  The search is lazy, "because a model can have millions of layouts", and a layout converts to and from plain data
  with `to_dict` and `from_dict`
  ([README L265-L266](https://github.com/ACCESS-NRI/access-config-utils/blob/v0.7.1/README.md?plain=1#L265-L266)).
- **Allocation strategies.** A tree of strategies under a `RootAllocation` says how many cores each component may
  receive, in one of four modes: `FixedAllocation`, `WeightedAllocation`, `FreeAllocation` and
  `WholeRangeAllocation`. Fixed counts are served first, then weights, then free components; the cores the free
  ones leave are idle. A count can be a fraction of the total, so that one strategy serves every size of a scaling
  study, and a `thread_range` allows OpenMP threads, one per rank by default
  ([allocations L1-L31](https://github.com/ACCESS-NRI/access-config-utils/blob/v0.7.1/documentation/docs/pages/user-guide/layouts/allocations.md?plain=1#L1-L31),
  [L137-L159](https://github.com/ACCESS-NRI/access-config-utils/blob/v0.7.1/documentation/docs/pages/user-guide/layouts/allocations.md?plain=1#L137-L159),
  [L189-L196](https://github.com/ACCESS-NRI/access-config-utils/blob/v0.7.1/documentation/docs/pages/user-guide/layouts/allocations.md?plain=1#L189-L196)).
- **Constraints.** A constraint is "a yes-or-no test" that drops a layout. The ready-made ones bound the process
  grid (an even or divisible dimension), how cores are shared out (idle fraction, rank ratio, equal cores), the
  subdomain each rank holds (divisibility, minimum size, aspect ratio) and the threads per rank
  ([constraints L1-L7](https://github.com/ACCESS-NRI/access-config-utils/blob/v0.7.1/documentation/docs/pages/user-guide/layouts/constraints.md?plain=1#L1-L7),
  [L98-L121](https://github.com/ACCESS-NRI/access-config-utils/blob/v0.7.1/documentation/docs/pages/user-guide/layouts/constraints.md?plain=1#L98-L121)).

[access-profiling](access-profiling.md) builds the ACCESS models on these: for example, every layout of the UM meets
`ProcessGridDimEvenConstraint(dim=0)` and `SubdomainAspectRatioConstraint(max_ratio=4.0)`
([components.py L34-L50](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/models/components.py#L34-L50)).

## Use it for

- Layout searches, through access-profiling, which requires `access-config-utils>=0.7`
  ([pyproject.toml L25](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/pyproject.toml#L25)) and reads and
  writes Rose files with its `RoseConfParser`
  ([rose_configuration.py L16-L19](https://github.com/ACCESS-NRI/access-profiling/blob/v0.3/src/access/profiling/rose_configuration.py#L16-L19)).
  See [domain decomposition](../optimisation/domain-decomposition.md) and
  [coupled load balance](../optimisation/coupled-load-balance.md).
- Editing a configuration by hand from Python without losing its comments or layout, for example a
  `nuopc.runconfig` or a `MOM_input`.

## Versions

- Tags: `v0.1` (2025-10-16), `v0.2` (2026-08-25), `v0.3` (2026-09-09), `v0.4` (2026-09-17), `v0.5` (2026-09-22),
  `v0.6` (2026-11-25), `v0.7` (2026-12-02) and `v0.7.1` (2026-12-03). A study's version is in the output of its
  `show_versions()` cell ([access-profiling](access-profiling.md#versions)).
- `layout_config.py`, with `find_layouts_with_maxncore`, is in `v0.1` to `v0.3`; `parallel_layouts.py`, with
  `iter_layouts`, from `v0.3` on
  ([v0.3 layout_config.py L61](https://github.com/ACCESS-NRI/access-config-utils/blob/v0.3/src/access/config/layout_config.py#L61);
  [v0.7.1 parallel_layouts.py L402](https://github.com/ACCESS-NRI/access-config-utils/blob/v0.7.1/src/access/config/parallel_layouts.py#L402)).
  The ACCESS-AM3 and ACCESS-rAM3 notebooks of access-model-scaling at `ac39fbf` import `find_layouts_with_maxncore`
  (cell 9 and cell 8), so they need `v0.3` or earlier.
- The parsers of Rose configurations, FMS field tables, JSON and `nuopc.runseq` first appear in `v0.6`
  ([v0.6 src/access/config](https://github.com/ACCESS-NRI/access-config-utils/tree/v0.6/src/access/config)).
