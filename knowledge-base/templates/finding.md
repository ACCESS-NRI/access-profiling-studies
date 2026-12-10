---
# A template for a page in findings/. Copy it to findings/<short-claim>.md, fill it in and delete the
# comments. One finding is one claim, and each new or changed finding is a commit of its own. The fields are
# described in ../README.md.

# One line of at most 160 characters, shown in INDEX.md: the claim itself.
summary: <The claim, in one line>
# Once the page no longer describes the current versions, say why in one line. A page is reviewed through
# its pull request, not by a field.
# outdated: <why>
# Terms from ../schema.yaml.
models: [ACCESS-XXX]
components: []
platforms: []
tags: []
# The configuration and model versions the claim was obtained with. `unknown` only with a person entry
# below, and then at low confidence.
obtained_with:
  - configuration: ACCESS-NRI/<configs-repository>@<tag>   # owner/repo@tag, else owner/repo@commit
    model_version: <module/version>   # the module the runs loaded; for a UM suite, the UM version
# low | medium | high: one study without repeated runs is at most medium, a person's account is low.
confidence: low
# The date of the latest evidence.
date: <YYYY-MM-DD>
# One or more of:
#   - studies/<path>.md@<revision>          a study, pinned to the revision the claim was drawn from
#   - https://github.com/<owner>/<repo>/commit/<sha>   a permalink to a commit or a tag
#   - <path in this repository>
#   - person: <name, with their agreement, or role>
#     date: <YYYY-MM-DD>
#     how: <own experience, a meeting, ...>
evidence:
  - studies/<path>.md@<revision>
# When another finding replaces this one: its path, such as findings/<other>.md. It makes this one outdated.
# superseded_by: findings/<other>.md
---

# <The claim, in a few words>

## Claim

<!-- The claim, in a few sentences, with what it holds for: the model, the configuration, the sizes. -->

## Evidence

<!-- What the evidence shows, with a link next to each fact. For a person's account, their own words. -->

## Caveats

<!-- What the claim does not show, and what could change it, such as another version. -->

## Open questions

<!-- What is not known or not verified yet, each a candidate study. -->
