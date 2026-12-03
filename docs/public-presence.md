# Public presence

Where this work lives online, what each location holds, and what has to stay in sync.

## Canonical URLs

| Location | URL | Contents |
|---|---|---|
| Portfolio site | https://otito254cyber.vercel.app/ | Rendered `index.html` plus `case-studies/*.html`. This is the link used in posts, resume lines and the LinkedIn profile. |
| Portfolio repository | https://github.com/otito254/otito254cyber | Source for the site plus `docs/` (writeups, PoCs, assessment reports) and `case-studies/`. This directory is a clone of it. |
| GitHub profile repo | https://github.com/otito254/otito254 | Profile README that mirrors the portfolio: status table, case study summaries, toolkit, rules. |

Marketing drafts stay local: `marketing/` is ignored by git and is never committed. `career/` is tracked and ships with the repository.

## Counters

| Source | Machines | Flags | State |
|---|---|---|---|
| This repository | 10 | 20 | Current. PingPong added 3 December 2026. |
| Deployed site | 09 | 18 | Current as of the 1 December 2026 deploy. Redeploy pending. |
| Profile README | 09 | 18 | Lags the repository. Update on the next sync. |

All three also agree on the CTF track: 38 of 38 flags, 35,825 points, rank 1 for Try Out 1434.

## Sync checklist

When a new case study lands:

1. Add `case-studies/<box>.html` plus `docs/<box>-writeup.md`, `docs/<box>-poc.*` and `docs/<box>-assessment-report.md`.
2. Bump the counters in `index.html` (machines pwned, flags captured) and add a card in the `#work` grid.
3. Update the case study list in `README.md` and the structure block.
4. Add the entry to the profile repo README and correct its status table.
5. Redeploy so the site matches the repository.
6. Point the marketing draft at the case study URL rather than the site root, then check any counters quoted in the post against the live page.

## Known gaps

- The profile repo is not cloned in this directory; edits to it are made on GitHub or through a throwaway clone in the scratch directory.
- Nimbus was published while the box may still be active. If the lab page shows it as active rather than retired, consider holding the case study until retirement to stay clear of HTB spoiler rules.