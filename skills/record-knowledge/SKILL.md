---
name: record-knowledge
description: Records knowledge about the performance of ACCESS models in the knowledge base, as a finding or on a reference page, with its evidence, confidence and versions, including what a person knows from experience or a meeting. Use when a study yields a claim worth keeping, when someone says "remember that", "add this to the knowledge base" or tells what they know about a model's performance, or when a source states a fact that belongs on a page. Not for merely answering from the knowledge base, nor for runs that already exist (use package-runs).
---

# Recording knowledge

Every claim in the knowledge base says where it comes from, how sure it is, and which versions it was obtained
with. The rules are in [the README of the knowledge base](../../knowledge-base/README.md#rules): read them
first.

## 1. Where it goes

- Search first: `grep -i <terms> knowledge-base/INDEX.md`. Extend a page that exists, or supersede a finding
  that the new knowledge replaces, rather than add a duplicate.
- A claim with evidence, such as "CICE6 limits ACCESS-OM3 at 100 km", is a finding: one page in `findings/`,
  in a commit of its own, with its page and `INDEX.md` only. A fact about a model, a component, a platform or
  a tool goes on that page. Each directory has [a template](../../knowledge-base/templates/).

## 2. Versions, evidence and confidence

- `obtained_with` states the versions, as the page of the model in
  [models/](../../knowledge-base/models/) says to write them.
- Pin a study as `studies/<path>.md@<revision>`, its current `revision`.
- Confidence follows the evidence ([Confidence](../../knowledge-base/README.md#confidence)): one study without
  repeated runs is at most `medium`, and an issue, a forum post or a person's account is `low`.

## 3. Knowledge from a person

1. **Ask whether runs that still exist support it.** If they do, package them first with
   [package-runs](../package-runs/SKILL.md), so that the knowledge rests on a study like any other, and draw
   the finding from it.
2. **Otherwise record their account in their own terms**, at `low` confidence, with a `person:` entry in
   `evidence`: who, the date, and how they know (their experience, a meeting). Ask what they know of the
   versions and the platform, and write `unknown` for the rest.
3. **Ask whether to name them.** Without their agreement, name their role or the meeting.
4. **Show them the result** before committing it.

What a person provided is never rewritten or removed afterwards, beyond a mechanical fix. Evidence that
disagrees goes next to it, as more evidence or an open question, and a person is told.

## 4. Finish

Run `python scripts/kb.py index` and `python scripts/kb.py check`, and fix what the check reports. Commit each
new or changed finding on its own.

## Gotchas

- Information whose versions cannot be established yields no finding, unless a person provides it, at `low`.
- Quote a cost in SU, a throughput in SYPD or another derived metric only where the source states it, with the
  source's versions. Compute none.
- A finding drawn from a study of other versions than those at hand is evidence to weigh. Say so wherever you
  cite it.
