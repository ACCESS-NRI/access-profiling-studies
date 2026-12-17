<!--
Fill in each section and delete these comments. Keep it short: say what changed and why, not how the diff reads.
AI agents: follow AGENTS.md, and report only what you actually ran. A check you skipped is unticked and says why.
-->

## Summary

<!-- What this changes and why, in a few sentences. Link the issue it closes, if any: "Closes #123". -->

## Changes

<!-- One bullet per change a reviewer should know about: a study, a page, a finding, a convention or the tooling. -->

-

## Checks

<!-- Tick what you ran and passed. For one you did not run, or that failed, leave it unticked and say why. -->

- [ ] `pre-commit run --all-files`: ruff, the index and `python scripts/kb.py check`
- [ ] `python -m pytest tests`, or `scripts/kb.py` and its tests are unchanged
- [ ] Every claim added cites its source at a tag or a commit, and states the versions it was obtained with
- [ ] What a person provided is attributed to them and kept as they wrote it, or nothing a person provided changed
- [ ] A changed notebook is committed with its study page, and each new or changed finding is a commit of its own
- [ ] Each commit an agent made carries its `Co-Authored-By:` trailer
- [ ] The branch is rebased onto the current tip of its base, with no merge commit in it

## Notes for reviewers

<!-- Optional: open questions, tradeoffs, assumptions made, follow-ups left out, or "None". -->
