# Knowledge base

This is what we know about the performance of the ACCESS models: how they run in parallel, where their
time goes, what has been measured, and what made them faster. It serves three purposes: improving the
code of the models, choosing their parallel layouts, and designing and analysing profiling studies.
Unless a page says otherwise, optimising performance here means making a model run faster. A page that
aims at something else, such as using fewer SU or less memory, says so.

It is written for coding agents first and for people second. So every page has the same shape, and every
claim says where it comes from and which versions of the configuration and the model it was obtained with.

Start from [INDEX.md](INDEX.md). It lists every page with its summary and versions. It is generated,
so search it (`grep -i cice knowledge-base/INDEX.md`) rather than edit it.

## What is where

| Directory | Each page is | For example |
|---|---|---|
| [`models/`](models/) | an ACCESS model: its components, how they run together, where its layout is set, and how its versions are written | `models/access-om3.md` |
| [`components/`](components/) | a component model or library: its decomposition, its performance settings and its timers | `components/mom6.md` |
| [`platforms/`](platforms/) | a machine the models run on | `platforms/gadi.md` |
| [`tools/`](tools/) | a tool that profiles the models or sets up their runs | `tools/access-profiling.md` |
| [`methodology/`](methodology/) | how to design, run and read a profiling study | `methodology/study-design.md` |
| [`optimisation/`](optimisation/) | a kind of optimisation: its concepts, where it applies to ACCESS models, and what is still open | `optimisation/io.md` |
| [`studies/`](studies/) | one study: its question, its setup, the versions it ran with and its results | `studies/access-model-scaling/ACCESS-OM3/dev-MC_25km_jra_ryf.md` |
| [`findings/`](findings/) | one claim, with its evidence, its confidence and the versions it was obtained with | |

[`glossary.md`](glossary.md) defines the terms, [`templates/`](templates/) has a template for each
directory, and [`schema.yaml`](schema.yaml) holds the vocabularies that the check enforces.

## Reading a page

A page starts with YAML frontmatter, and its first heading is its title. The fields are:

| Field | Pages | Meaning |
|---|---|---|
| `summary` | all | One line of at most 160 characters, shown in the index. |
| `models`, `components`, `platforms`, `tags` | any | What the page applies to, in the terms of `schema.yaml`. |
| `obtained_with` | findings, models, components, complete studies | The configuration and model versions the information was obtained with (see [Versions](#versions)). |
| `progress` | studies | `planned`, `running`, `complete` or `abandoned`. |
| `evidence` | studies, findings | Where the information comes from (see [Evidence](#evidence)). |
| `revision` | complete studies | The revision of the notebook the page describes (see [Studies and their revisions](#studies-and-their-revisions)). |
| `date` | findings, complete studies | For a finding, the date of its latest evidence. For a study, the date of its runs. |
| `confidence` | findings | `low`, `medium` or `high` (see [Confidence](#confidence)). |
| `outdated` | any | Why the page no longer describes the current versions, in one line, shown in the index (see [Outdated is not wrong](#outdated-is-not-wrong)). Left out while it does. |
| `superseded_by` | studies, findings | The page that replaces this one, which makes this one outdated. |

### Versions

Information about a model holds for the versions it was obtained with, and the models change with every
release. So measured or configuration-specific information states its versions, in `obtained_with`:

```yaml
obtained_with:
  - configuration: ACCESS-NRI/access-om3-configs@release-MC_25km_jra_ryf-2.0   # owner/repo@tag, else owner/repo@commit
    branch: dev-MC_25km_jra_ryf        # only when the configuration is a commit of an untagged branch
    model_version: access-om3/2025.08.001   # the module its config.yaml loads; for a UM suite, the UM version
    note: blocks of 15 by 9 in ice_in, a change that was not committed   # optional: what the versions do not say
```

- A payu configuration loads its model through the `modules` of its `config.yaml`, so its tag or commit
  fixes the model version. A study may load another module instead, through its control options, and the
  version is then the one it loaded.
- A Rose suite is written `<suite>@<revision>`, or as the repository and tag it was taken from.
- Each page in `models/` says how the versions of that model are written.
- A page that covers several versions marks each table or paragraph that is specific to one of them with
  "As of `<configuration>`".
- A value may be `unknown` in three cases. The first is a person's account. The second is runs that a
  person packaged but whose versions can't be read. In both, the evidence has a `person:` entry, and a
  finding is then at `low` confidence. The third is the page of an external study whose source does not
  state the version, with a `note:` that says so. No finding rests on such a version.

**Applying knowledge.** Compare `obtained_with` with the version you are working on. Information obtained
with another version is evidence to weigh, not a fact about the version at hand, and saying so is part of
citing it.

### Evidence

Each entry of `evidence` takes one of four forms:

```yaml
evidence:
  - studies/access-model-scaling/ACCESS-OM3/dev-MC_25km_jra_ryf.md@ac39fbfd3c2f   # a study, pinned to a revision
  - https://github.com/ACCESS-NRI/access-om3-configs/commit/0123456789abcdef   # a permalink to a commit or tag
  - ACCESS-OM3/some-study.ipynb   # a path in this repository
  - person: OM3 developer   # a person: their name, with their agreement, or else their role or meeting
    date: 2026-11-30   # the day they gave it; when their runs or experience date from goes in how
    how: experience with the 25 km configuration   # e.g. ran the packaged runs, experience, a meeting
```

A link to a file on GitHub names a commit or a tag, never a branch such as `main`. A link to lines of a file that
GitHub renders, such as Markdown or reStructuredText, adds `?plain=1` before the lines, such as
`payu.md?plain=1#L253-L271`, or GitHub shows the rendered file without them. A forum post is cited by its own
link, such as `https://forum.access-hive.org.au/t/5446/5`.

## Rules

### No claim without a source

- Cite the source of each claim next to it, with a permalink.
- Give an SU cost, a number of simulated years per day (SYPD), or any other derived metric only where the
  source states it. These are computed by [access-profiling](tools/access-profiling.md), never here. A
  metric it does not compute yet is a gap to fill there, not a calculation to do in a page or a notebook.
- Put what is not verified under "Open questions", not in the text.
- Information whose versions can't be established yields no finding. A person's account, or runs a person
  packaged, may say `unknown` instead, at `low` confidence.

### Confidence

- One study without repeated runs is at most `medium`.
- An issue or a forum comment is `low`, unless a merged pull request confirms it.
- Runs a person made count like any study, once packaged as one. A person's account without runs, from
  experience, recollection or a meeting, is `low`.
- `high` needs repeated runs, or several studies that agree.

### Review

Every change to the knowledge base, a person's or an agent's, goes through a pull request, and merges only once
a person has checked it. So what is on `main` has been reviewed, and what an open pull request adds or changes
is a draft. Pages carry no state of review: git keeps it.

- An agent proposes its changes through a pull request. It never pushes to `main`, nor merges a pull request.
- A pull request merges with a merge commit, the only method `main` allows, so each of its commits reaches `main`
  with its trailer. A squash would credit a person's lines to an agent, and fold findings that are commits of
  their own into one.
- On a branch, `git diff --name-only origin/main...HEAD -- knowledge-base` lists the pages that are drafts,
  those of the pull requests it is stacked on included.

### People's content is attributed and kept

- Runs a person made are packaged as a study, with a notebook and a study page like every other study
  (the [package-runs](../skills/package-runs/SKILL.md) task guide), rather than described in words. So they
  look the same as every other study, and they are checked the same way.
- Anything else a person provides is recorded in their own terms. A finding gets a `person:` entry in its
  evidence, and a sentence on another page ends with "(name or role, date)".
- A person is named only with their agreement. Otherwise, name their role or the meeting.
- What a person wrote is told by its attribution, or by `git blame`: lines from commits without an agent's
  `Co-Authored-By:` trailer.
- Agents never rewrite or remove what a person provided, beyond a mechanical fix such as a link, the
  formatting or the frontmatter. Superseding it, or marking it `outdated`, keeps it, and is allowed. Where
  other evidence disagrees, agents add that evidence, or an open question, next to it, and tell a person.

### Outdated is not wrong

A page is outdated once it no longer describes the current versions: its `outdated` says why, or its
`superseded_by` names the page that replaces it. The page stays, as the record of what its versions gave.
Studies and findings are superseded, never deleted: the new page links to the old one, and the old one gets
`superseded_by`. Each new or changed finding is a commit of its own.

### Naming

- File names are lowercase kebab-case, with dots allowed: `access-esm1.6.md`, `coupled-load-balance.md`.
- A study page mirrors its notebook. The notebook `<Model>/<study>.ipynb` of this repository has the page
  `studies/<Model>/<study>.md` once git tracks it. Notebooks go in the directory of their model, nowhere else.
- The page of a notebook from another repository sits under that repository's name:
  `studies/access-model-scaling/ACCESS-OM3/dev-MC_25km_jra_ryf.md`. These are listed in `schema.yaml`, and
  study pages keep the case of their notebooks.

## Studies and their revisions

Every study has a notebook: in this repository at `<Model>/<study>.ipynb`, or in a repository listed in
`schema.yaml`. Some notebooks are revised with each release of their configuration or model, and the
pages must follow them.

- **A study that is never revised needs nothing more.** Its page and its findings keep stating the
  versions they were obtained with.
- **A revised notebook updates its study page in place.** The new revision goes on top, with its
  `obtained_with`, its date and its results. The earlier revisions move under "Revisions", each with its
  versions, its permalink and one line of results, or, where a person wrote it, their text word for word.
- **`revision` names the notebook revision that the page describes.** For a notebook in this repository,
  it is the first 12 characters of the SHA-256 of the notebook file. For a notebook elsewhere, it is the
  first 12 characters of the commit in the evidence permalink, which is its only permalink to its notebook.
  Quote it (`revision: "0123456789ab"`): YAML reads some, such as `1123e3430635`, as numbers.
- **Findings pin the revision they were drawn from**: `studies/…/x.md@<revision>`.
- **The check keeps them in sync.** A `complete` study whose notebook no longer matches `revision` fails.
  Setting `progress: running`, in the same commit as the change to the notebook, suspends that check while
  the revision is under way. A finding that is not outdated and is pinned to an older revision fails
  until it is checked again. It is then confirmed (pinned again, with the new versions added to
  `obtained_with`), superseded by a finding for the new versions, or given an `outdated` reason. While the study is
  `running`, its findings wait for it, so that the study and each finding are committed on their own; the
  study is set back to `complete` once they are checked.
- **Upstream changes are caught weekly.** `python scripts/kb.py sources` reports the external notebooks
  that changed since their pinned commit, that were removed or archived, and those with no study page yet.
  It leaves out the outdated study pages, which keep the record of what their versions gave. When the weekly
  run in CI finds any, it opens an issue with the list.
- A study is superseded only by another study, for example when an upstream notebook is archived because
  a new configuration replaced it.

## Contributing

There are three ways to contribute:

1. **Hand an agent your existing runs.** It packages them as a study, with a notebook and a study page
   (the [package-runs](../skills/package-runs/SKILL.md) task guide).
2. **Tell an agent what you know.** It records it, attributed to you (the
   [record-knowledge](../skills/record-knowledge/SKILL.md) task guide).
3. **Write a page yourself**, starting from its template in [`templates/`](templates/).

With [pre-commit](https://pre-commit.com) installed (`pip install pre-commit`, then `pre-commit install`),
each commit regenerates `INDEX.md` and runs the check. If the check fails, it says what to fix, and CI runs
the same check on every pull request.

## Checking

```shell
pip install ruamel.yaml pytest pre-commit   # all the knowledge base needs
python scripts/kb.py check                  # every rule above that a script can check
python scripts/kb.py index                  # regenerate INDEX.md
python scripts/kb.py sources                # compare the external study pages with their repositories (needs git and network)
python -m pytest tests                      # the tests of kb.py
```
