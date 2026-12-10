---
# A template for a page in components/. Copy it to components/<component>.md, such as components/mom6.md,
# fill it in and delete the comments. The fields are described in ../README.md.

# One line of at most 160 characters, shown in INDEX.md.
summary: <What the component does, and how it is decomposed, in one line>
# Once the page no longer describes the current versions, say why in one line. A page is reviewed through
# its pull request, not by a field.
# outdated: <why>
# Terms from ../schema.yaml: the models that use it, and the component itself.
models: [ACCESS-XXX]
components: [XXX]
# The configurations and model versions this page's facts were checked against.
obtained_with:
  - configuration: ACCESS-NRI/<configs-repository>@<tag>   # owner/repo@tag, else owner/repo@commit
    model_version: <module/version>   # the module config.yaml loads; for a UM suite, the UM version
---

# XXX

<!-- One paragraph: what the component simulates or does, and which ACCESS models use it. -->

## Source

<!-- The upstream repository, the ACCESS-NRI fork, and how the version built into each model is found. -->

## Decomposition

<!-- How the work is divided among MPI ranks and threads, the settings that control it, and the constraints
     on them, as of a configuration. -->

## Performance settings

<!-- Other settings that change the run time, such as I/O, time steps or solvers, with their sources. -->

## Timers

<!-- Where the component's timers are written, how to turn them on, and the regions worth reading. Link the
     log formats page of access-profiling. -->

## Findings

<!-- Links to the findings about this component, through the index: ../INDEX.md#findings-access-xxx -->

## Open questions

<!-- What is not known or not verified yet, each a candidate study. -->
