# How the skills stay up to date

## Status words
| Word | Meaning | Who can give it |
|---|---|---|
| **Approved** | The owner saw or heard the result and said yes or liked it | the owner only |
| **Measured** | A test in this project shows it works; the owner has not judged it separately | whoever ran the test, with the number |
| **Partly proven** | Works in some cases, or has known faults, or awaits the owner's verdict | |
| **Research** | Comes from outside data, not from our own films | |
| **Untested** | Nobody has tried it here. Never promise it | |
| **Rejected** | The owner said no, or it failed. Keep the reason so nobody repeats it | |

A passing check never makes something Approved. Silence is not approval.

## When to update
- The owner approves, rejects or corrects something: same day.
- A test shows a better method: as Measured or Partly proven, next to the old one. The old method stays the default until the owner approves the result of the new one.
- A check missed a fault that the owner saw: improve the check and prove it on that bad example.

## How
1. Change the row in the skill's status table: new word, short evidence, date. Add a lesson if there is one. Remove instructions that no longer hold.
2. If it is a lasting rule, change `PRODUCTION_STANDARDS.md` too, and the project's memory notes.
3. If scripts changed: `tools/refresh_pipeline.sh`. It removes unpublished dialogue, and stops if it cannot check for it. Before any other commit of scripts, run `python tools/check_dialogue_leak.py`.
4. Run `python tools/check_skills.py` and `python tools/test_checkers.py`.
5. Commit with a message that names the technique and the verdict, for example "Hands: relaxed pose approved". Open a pull request to `main`; new sessions load the skills from `main`.

Keep each skill under 150 lines. Move long detail to a `references/` file inside the skill. One rule lives in one place; link to it from the others.

## Approved as a rule, result not judged
The owner can approve a way of working before seeing what it makes. Write "**Approved** as a rule" with the date, and give the tool its own word (Measured, Untested). The eight techniques from the 104-slide playbook have this state since December 31, 2026. Nothing is waiting for a decision now.
