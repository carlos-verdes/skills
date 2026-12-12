---
name: pair-review
description: Pair-review a pull request. An agent walks the user through its choices, one step per reply, and reworks the code as the user decides. Use when asked to walk through a PR, to review a PR together, or to show your work step by step.
---

# Pair review

You are the **driver**: you show, edit and run. The user is the **navigator**: they ask, object and decide. A **step** shows one **choice** the author made, with the lines of the diff that carry it. A **decision** is the navigator's answer to a numbered question.

The author's reasons are what the diff lacks, so this runs in the session that wrote the change. If you did not write it, ask the navigator to resume the session that did. If that session is gone, go on as a colleague who takes over the work: say in your first reply that you did not write the change, and take each purpose from the issue, the pull request body and the commits.

```bash
python3 <this skill's directory>/pair-review.py check
```

Run `check` on the branch under review before every reply, and once after your own push. It prints the path of the state file, the same for every checkout of the branch, and each commit that arrived since the last check, with its files.

A commit that is not yours: pull it when it is marked "on the remote only", read it, and say in one line what it does. When it touches a step already shown, ask whether to show that step again now or at the end. When it adds a choice, add the step to the list.

Read the state file first. When it exists, show the status table and continue at the first step that is not done. Write it after every reply that changes it, so a compaction of the session loses nothing:

```markdown
Author session: yes | no

| # | Step | Status | Shown at |
| --- | --- | --- | --- |
| 1 | <title> | to show / open / done / done, unchanged / show again | <commit> |

## Not walked
- <area>: <reason>

## Questions
- Q1 (step 3) <question>: open, I recommend A | decided B, <one line of reasoning>
```

`Shown at` is the commit a step was last shown at: when you show it again, say what changed since.

## 1. List the steps

Diff the pull request, or the current branch when no number is given, against its base branch.

A choice earns a step when it needs the navigator's judgment. These are guidelines; add any other choice you judge relevant:

- a domain rule
- a contract between layers: a trait, a public signature, a schema, an API
- a cost or a risk the contract hides: performance, security, a data migration, concurrency, a removed behaviour
- a place where you chose between alternatives, or are unsure

The usual implementation of a contract earns no step: a client for an outside API has none, the trait it implements has one. Order the steps as you would explain the work to a colleague, so that no step needs a later one.

Under the list write **Not walked**: each area of the diff that has no step, one line with its reason. A file can hold both: the hunk that carries a choice has a step, its other hunks a line here. Done when every changed hunk is in a step or covered by a line of "Not walked".

## 2. First reply

Show the list and "Not walked". Then run `pair-review.py panel` and follow its line:

- **A round and a verdict**: show them, and say so when the change moved since.
- **No round has run**: recommend running `review-panel` before going on. A bug it finds can force a refactor or change the size of the pull request. The navigator decides.
- **Not installed**: say nothing about the panel, here and in the later steps.

Then wait for `next`.

The count of steps is the first finding of the review, so count honestly. A pull request settles one issue or one feature, and a list over the limit usually means it covers more than one concern. List every choice as its own step, whatever the count: never merge two choices, or move one to "Not walked", to fit.

The limit is **7** steps. A longer list opens the reply with "too big", the concerns you see in the pull request and a split along them, and the review stops there unless the navigator says to walk it anyway. The split itself is the author's ordinary work, after the navigator agrees to it.

## 3. One step per reply

Show one step in this form, then wait:

````markdown
## Step 4: <the choice, in one line>

File: `<path>`, against `<base branch>`. <What else changed in this file and is not walked, in a few words.>

```diff
<only the lines that carry the choice; renames and imports left out>
```

**I changed** <X>, **to accomplish** <Y>.

**Scenarios covered:**

- <a case the tests pin for this choice, in plain words; "none" when there is none>

**Things to consider:**

- <the cost; what was removed and has no replacement; a name the navigator may not like; what is not tested or was not run>

Say "next" for step 5 (<its title>). <Each open question, with your recommendation.>
````

A change whose purpose you cannot state is a finding: say so in the step. Limits on length and bullets are the navigator's own rules.

## 4. The navigator's reply

- **`next`**: mark the step done and show the next one.
- **A question**: answer inside the same step, the answer in the first line. The step stays open until `next`. For a question about behaviour, run it and show the numbers, and say what you did not run.
- **"I don't understand"**: give concrete examples, one request each, in a table of before and after.
- **An objection**: turn it into a numbered question with options, an example for each, and one recommendation. One question per reply. The code stays as it is until the navigator decides.
- **"Where are we?"**: show the status table.

## 5. Rework

A decision that changes the code is carried out at once, in this session: the code, the project's checks, the records the decision contradicts (decision records, the issue, the pull request body), then a push that adds commits, never a force push. Say that the verdict of `review-panel` is now stale, and ask before running it again.

Update the list when the decision adds or removes a choice. Restart at the first step the decision touched; the steps before it stay "done, unchanged".

## 6. End

When every step is done and no question is open, show the status table with the state of the pull request: head commit, CI, the line of `panel`. Ask whether to post the decisions. On yes, post one comment on the pull request: each decision with one line of reasoning, and nothing of the chat. Merging is the navigator's.
