---
# A template for a page in models/. Copy it to models/<model>.md, such as models/access-om3.md, fill it in
# and delete the comments. The fields are described in ../README.md.

# One line of at most 160 characters, shown in INDEX.md.
summary: <What the model is, and what limits its performance, in one line>
# Once the page no longer describes the current versions, say why in one line. A page is reviewed through
# its pull request, not by a field.
# outdated: <why>
# Terms from ../schema.yaml.
models: [ACCESS-XXX]
components: [MOM6, CICE6]
# The configurations and model versions this page's facts were checked against.
obtained_with:
  - configuration: ACCESS-NRI/<configs-repository>@<tag>   # owner/repo@tag, else owner/repo@commit
    model_version: <module/version>   # the module config.yaml loads; for a UM suite, the UM version
---

# ACCESS-XXX

<!-- One paragraph: what the model is and what it is used for, with a link to its documentation. -->

## Components and coupling

<!-- The components, the coupler, and how they exchange fields. Link each component's page. -->

## How it runs

<!-- Whether the components run concurrently on their own cores, take turns on shared cores, or run as
     one program (MPMD). What this means for the layout and for the critical path. -->

## Configurations and versions

<!-- The configuration repository, its branch and tag naming, and how the versions of this model are written
     in obtained_with: which file states the model version, and what a study may override. -->

## Where the layout is set

<!-- As of <configuration>: a table of the files and keys that set the cores, the decomposition and the
     threads of each component. Link the page of access-profiling that covers it. -->

| Component | File | Keys |
|---|---|---|

## Profiling

<!-- The access-profiling application or preset for this model, the timers it reads, and how to turn them on. -->

## Findings

<!-- A link to this model's findings in the index: ../INDEX.md#findings-access-xxx -->

## Open questions

<!-- What is not known or not verified yet, each a candidate study. -->
