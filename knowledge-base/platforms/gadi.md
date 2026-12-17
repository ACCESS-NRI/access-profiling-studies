---
summary: NCI's Gadi, where ACCESS models run. Jobs over one node take whole nodes, so a layout should fill them.
platforms: [gadi-sapphire-rapids, gadi-cascade-lake, gadi-broadwell, gadi-skylake]
tags: [cost, process-placement, compiler-flags]
---

# Gadi

Gadi is the supercomputer of the National Computational Infrastructure (NCI), on which ACCESS-NRI builds and
runs the ACCESS models
([ACCESS-OM3 README L31-L35](https://github.com/ACCESS-NRI/ACCESS-OM3/blob/2026.05.004/README.md?plain=1#L31-L35);
[ACCESS-ESM1.6 README L14-L18](https://github.com/ACCESS-NRI/ACCESS-ESM1.6/blob/2026.04.002/README.md?plain=1#L14-L18)).
It has several types of nodes, each served by its own queues. The configuration of a
model names its queue: payu configurations in the `queue` of their `config.yaml`, Rose suites in their suite
(see each page in [models/](../models/)).

Everything on this page that cites no other source is from NCI's documentation, as of 2026-12-03: the
[Queue Structure](https://opus.nci.org.au/spaces/Help/pages/90308824/Queue+Structure) page (version 12,
last updated on 2023-04-26, in a user guide that NCI marks "to be archived") and the
[Queue Limits](https://opus.nci.org.au/spaces/Help/pages/90308823/Queue+Limits) page (version 7, last
updated on 2025-07-31). Check them before relying on a number here.

## Nodes

| Node type (`platforms` term) | Queues | Processors per node | Cores per node | NUMA layout | Memory per node |
|---|---|---|---|---|---|
| Sapphire Rapids (`gadi-sapphire-rapids`) | `normalsr`, `expresssr` | 2 × Intel Xeon Platinum 8470Q, 2.1 GHz | 104 | 2 sockets × 4 NUMA nodes × 13 cores | 512 GiB, 64 GB per NUMA node |
| Cascade Lake (`gadi-cascade-lake`) | `normal`, `express` | 2 × Intel Xeon Platinum 8274, 3.2 GHz | 48 | 2 sockets × 2 NUMA nodes × 12 cores | 192 GB, 48 GB per NUMA node |
| Broadwell (`gadi-broadwell`) | `normalbw`, `expressbw` | 2 × Intel Xeon E5-2690v4, 2.6 GHz | 28 | 2 sockets × 1 NUMA node × 14 cores | 128 or 256 GB |
| Skylake (`gadi-skylake`) | `normalsl` | 2 × Intel Xeon Gold 6130, 2.1 GHz | 32 | 2 sockets × 2 NUMA nodes × 8 cores | 192 GB, 48 GB per NUMA node |

From the [Queue Structure](https://opus.nci.org.au/spaces/Help/pages/90308824/Queue+Structure) page. The
Sapphire Rapids nodes are 720 nodes, 74,880 cores in all, with a turbo frequency of up to 3.8 GHz that "is not
always achievable". The other queues (`hugemem`, `megamem`, `gpuvolta`, `copyq`, `dgxa100` and the
Broadwell large-memory queues) are for jobs that need much memory, GPUs or data transfers.

A NUMA node is a group of cores with its own memory: a core reads the memory of its own NUMA node faster than
that of another ([hwloc documentation L2477-L2481](https://github.com/open-mpi/hwloc/blob/hwloc-2.16.0/doc/hwloc.doxy#L2477-L2481)).
Where ranks and threads sit on these NUMA nodes is the subject of
[process placement](../optimisation/process-placement.md).

## Queues

As of the [Queue Limits](https://opus.nci.org.au/spaces/Help/pages/90308823/Queue+Limits) page:

- A job of up to one node requests any number of its cores: 1 to 104 on `normalsr`, 1 to 48 on `normal`. A
  larger job requests a multiple of the cores of a node: of 104 on `normalsr` and `expresssr`, of 48 on
  `normal` and `express`.
- The longer the walltime, the fewer the cores a job may request. On `normalsr`, 48 hours for up to 1040
  cores, 24 hours up to 2080, 10 hours up to 4160, and 5 hours up to 10400. On `normal`, 48 hours for up to
  672 cores, 24 hours up to 1440, 10 hours up to 2976, and 5 hours up to 20736. A larger request needs an
  exception, asked of NCI with its reasons, such as a scaling study that shows linear speedup beyond the
  limit.
- A job may request at most 500 GB of memory per node on `normalsr`, and 190 GB on `normal`.
- The express queues are for jobs that need a quick turnaround, "at a higher service unit charge"
  ([Queue Structure](https://opus.nci.org.au/spaces/Help/pages/90308824/Queue+Structure)), and have lower
  limits.

The walltime limits bound how much a run can simulate in one job at a given size.

## Charging

A job is charged in service units (SU), at its queue's rate per hour of a "resource". The
[Queue Limits](https://opus.nci.org.au/spaces/Help/pages/90308823/Queue+Limits) page counts the resources
of a job as

```
ncpus_request * max[1, (ncpus_per_node / mem_per_node) * (mem_request / ncpus_request)]
```

So a job pays for the cores it requests or, if it requests more memory per core than a node's memory
divided by its cores, for the cores whose memory it takes. Together with the rule of whole nodes, this
shapes layouts:

- **Idle cores are paid for.** A run over one node pays for whole nodes, so a layout whose components need
  105 cores on Sapphire Rapids pays for 208. Layouts are chosen so that the cores of all components fill
  whole nodes.
- **Memory can cost cores.** A job that requests more than a node's memory per core is charged as if it
  used more cores.
- **Each queue has its own rate**, so the same run costs different amounts on different node types, and the
  express queues cost more than the normal ones.

The rates themselves are on NCI's pages. The cost of a run, in SU, is computed by
[access-profiling](../tools/access-profiling.md), never in this repository (see
[metrics](../methodology/metrics.md)).

## Building for the nodes

NCI says that an application may need to be recompiled for the Sapphire Rapids nodes, recommends the latest Intel
LLVM compiler, and gives a build with runtime dispatch for every node type of Gadi:
`icx -O3 -march=broadwell -axSKYLAKE-AVX512,CASCADELAKE,SAPPHIRERAPIDS`. It also suggests testing
`-qopt-zmm-usage=high`, which prefers 512-bit wide instructions: some floating-point heavy codes may gain from it,
and others slow down ([Queue Structure](https://opus.nci.org.au/spaces/Help/pages/90308824/Queue+Structure)).
How the ACCESS models are built is on [compiler flags](../optimisation/compiler-flags.md).

## Open questions

- Which node type gives the lowest cost per simulated year for each ACCESS model, at the sizes in use? No
  study here compares node types yet.
- NCI's Queue Structure page sits in a user guide marked "to be archived": check where its content moves.
