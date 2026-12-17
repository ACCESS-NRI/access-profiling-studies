---
name: revise-study
description: Keeps a study page and the findings drawn from it in step with a notebook that was revised, here for a new release of its configuration or model, or upstream as reported by python scripts/kb.py sources. Use when a configuration or model is released and a study should be re-run, when kb.py check reports a study or a finding out of step with its notebook, or when kb.py sources reports an upstream notebook that changed, moved or appeared. Not for a new study (use design-study).
---

# Revising a study

Some notebooks are re-run with each release. Their pages are updated in place, and the findings pinned to the
earlier revision are checked again, so that nothing in the knowledge base describes a revision without saying
so ([Studies and their revisions](../../knowledge-base/README.md#studies-and-their-revisions)).

## A notebook of this repository

1. **Start the revision.** In one commit, change the notebook's control (the release tag or commit, or the
   module it loads) and set its page to `progress: running`. The check then waits for the revision.
2. **Re-run.** A person runs the cells that act on the study. Agents run none of them.
3. **Analyse** the new results with [analyse-study](../analyse-study/SKILL.md).
4. **Update the page in place.** The new revision goes on top: its `obtained_with`, its `date`, its results
   and its summary. The earlier revision moves under "Revisions", with its versions, the permalink of the
   notebook at the commit before the change, and one line of results. Where a person wrote the page, their
   text for the earlier revision moves there word for word instead. Set `revision` to the first 12
   characters of the notebook's SHA-256 (`sha256sum <notebook> | cut -c1-12`). Keep `progress: running`
   until step 5 is done, or set `progress: complete` now if no finding is pinned to the study. Commit the
   notebook and the page together.
5. **Check every finding pinned to the earlier revision**:
   `grep -rl "studies/<Model>/<study>.md@<earlier revision>" knowledge-base/findings`. For each, in a commit of
   its own, either confirm it (pin the new revision, and add the new versions to its `obtained_with`), supersede
   it with a finding for the new versions, or set `outdated:` to say why. Confirm a finding only if its words still
   hold for the new revision: one that quotes the earlier results is superseded. Then set `progress: complete`,
   in a commit of its own. While the study is `running`, the check does not hold its findings to the new
   revision; once it is `complete`, it does.
6. **Check the "As of" facts** that the study supports on the pages of its model and components.
7. Run `python scripts/kb.py index` and `python scripts/kb.py check`.

## A notebook of another repository

`python scripts/kb.py sources` lists what changed upstream since each page was written. Nothing is re-run:

- **A notebook that changed**: read it at the new commit, and update the page as in step 4. Its new permalink
  replaces the old one in `evidence`, and the old one moves under "Revisions" with its results. The first 12
  characters of the new commit, quoted, are its `revision`, and `progress: running` holds while its findings are
  checked. Then steps 5 to 7.
- **A notebook that was archived or removed**: when a new notebook replaced it, write a page for the new one,
  and set `superseded_by` on the old page. When none did, set `outdated:` on the old page to say so. Its findings
  are superseded or outdated, as in step 5. A page is never deleted, and `kb.py sources` no longer reports it.
- **A new notebook**: write its page from [the template](../../knowledge-base/templates/study.md), like the
  other pages of that repository.

## Gotchas

- The revision of a notebook here is the SHA-256 of the file. Re-running a cell, or clearing its outputs,
  changes it. Commit the notebook once its run is final, with its page.
- `outdated` means that a page no longer describes the current versions, not that it was wrong. Keep the
  text: it is the record of what those versions gave.
- What a person provided is never rewritten. Supersede it or mark it outdated, and tell a person.
