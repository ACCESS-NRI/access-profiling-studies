---
# A template for a page in studies/. A notebook of this repository, <Model>/<study>.ipynb, has the page
# studies/<Model>/<study>.md. A notebook of a repository listed in ../schema.yaml has the page
# studies/<repository>/<its path>.md. Fill it in and delete the comments. The fields are described in
# ../README.md.

# One line of at most 160 characters, shown in INDEX.md: the question, and the answer once complete.
summary: <The question the study answers, and its answer once complete>
# Once the page no longer describes the current versions, say why in one line. A page is reviewed through
# its pull request, not by a field.
# outdated: <why>
# Terms from ../schema.yaml.
models: [ACCESS-XXX]
components: []
platforms: [gadi-sapphire-rapids]   # each node type the runs used, such as [gadi-sapphire-rapids, gadi-cascade-lake]
tags: [scaling]
# planned | running | complete | abandoned. Set running in the same commit as a change to the notebook.
progress: planned
# The configuration and model versions of the runs. Required once complete. A planned study gives those it
# intends to use.
obtained_with:
  - configuration: ACCESS-NRI/<configs-repository>@<tag>   # owner/repo@tag, else owner/repo@commit
    branch: <branch>   # only when the configuration is a commit of an untagged branch
    model_version: <module/version>   # the module the runs loaded; for a UM suite, the UM version
# The notebook: its path in this repository, or the permalink to it at a commit of another repository
# (https://github.com/<owner>/<repo>/blob/<commit>/<path>.ipynb). Runs that a person packaged also credit
# whoever ran them:
#   - person: <name, with their agreement, or role>
#     date: <YYYY-MM-DD>
#     how: ran the packaged runs
evidence:
  - ACCESS-XXX/<study>.ipynb
# Once complete: the revision of the notebook, which is the first 12 characters of its SHA-256 here (python
# scripts/kb.py check prints it), or of the commit of its permalink elsewhere; and the date of the runs.
# revision: "<12 hex characters>"   # quoted, or YAML may read it as a number
# date: <YYYY-MM-DD>
---

# <The question, in a few words>

## Question

<!-- The one question the study answers, and why it matters. A suite of existing runs may answer several:
     state each. -->

## Setup

<!-- The configuration and versions, the experiments (sizes, layouts, settings varied), the repeats, the
     regions read, and the platform. -->

## Results

<!-- What the runs show, from the tables and plots of the notebook. Metrics come from access-profiling. -->

## Summary

<!-- The answer, in a few lines, with what it holds for. -->

## Revisions

<!-- For a revised notebook: each earlier revision, with its versions, permalink and one line of results. -->

## Open questions
