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
3. If scripts changed: `tools/refresh_pipeline.sh`.
4. Run `python tools/check_skills.py` and `python tools/test_checkers.py`.
5. Commit with a message that names the technique and the verdict, for example "Hands: relaxed pose approved". Open a pull request to `main`; new sessions load the skills from `main`.

Keep each skill under 150 lines. Move long detail to a `references/` file inside the skill. One rule lives in one place; link to it from the others.

## Proposed, waiting for the owner's decision (December 31, 2026)
All free, all **Untested** as rules. Move each into its skill only after a yes; delete it after a no.

| Proposal | Skill |
|---|---|
| Approve a grey draft before colour, hair and cloth | rendering |
| A standard 10-second movement test after every body change | movement |
| One tested grip per object | hands |
| A required shot plan form: size, angle, lens, action, line, seconds, feeling | cinematography |
| A top-down map of each scene | cinematography |
| Pictures of the empty room from several angles | cinematography |
| An 18-point fault list, with checks for blink rhythm, frozen listeners and the wrong mouth moving | quality control |
| One numbered original for each approved asset | characters |
