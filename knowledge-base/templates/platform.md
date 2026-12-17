---
# A template for a page in platforms/. Copy it to platforms/<machine>.md, fill it in and delete the
# comments. The fields are described in ../README.md.

# One line of at most 160 characters, shown in INDEX.md.
summary: <The machine, and what about it shapes the layouts of the models>
# Once the page no longer describes the current versions, say why in one line. A page is reviewed through
# its pull request, not by a field.
# outdated: <why>
# Terms from ../schema.yaml.
platforms: [<node-type>]
---

# <Machine>

<!-- One paragraph: who runs the machine, and which ACCESS models run on it. -->

## Nodes

<!-- As of <date>: for each node type, the processors, the cores, the memory and the NUMA layout per node,
     with a link to the operator's documentation. -->

## Queues

<!-- The queues of each node type, and their limits on cores and walltime. -->

## Charging

<!-- How jobs are charged, in words: what a job pays for, and how that shapes a layout. Rates belong to the
     operator's documentation, and costs are computed by access-profiling. -->

## Open questions

<!-- What is not known or not verified yet, each a candidate study. -->
