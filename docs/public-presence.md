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
| This repository | 09 | 18 | Current. `index.html`, case studies and docs agree. |
| Deployed site | 08 | 16 | Stale until the next deploy. |
| Profile README | 08 | 16 | Stale until edited. |

The CTF track has the same gap. This repository records 38 of 38 flags, 35,825 points, rank 1 for Try Out 1434, which matches `docs/ctf-try-out-1434-writeup.md`, `docs/ctf-try-out-1434-report.md`, `case-studies/ctf-try-out-1434.html` and `index.html`. The deployed site and the profile README still show 32 of 38, 30,125 points, rank 164.

## Sync checklist

When a new case study lands:

1. Add `case-studies/<box>.html` plus `docs/<box>-writeup.md`, `docs/<box>-poc.*` and `docs/<box>-assessment-report.md`.
2. Bump the counters in `index.html` (machines pwned, flags captured) and add a card in the `#work` grid.
3. Update the case study list in `README.md` and the structure block.
4. Add the entry to the profile repo README and correct its status table.
5. Redeploy so the site matches the repository.
6. Point the marketing draft at the case study URL rather than the site root, then check any counters quoted in the post against the live page.

## Known gaps

- The deployed site and the profile README are one machine behind this repository until they are redeployed and edited.
- The profile repo is not cloned on this machine; edits to it are made on GitHub.
- Nimbus was published while the box may still be active. If the lab page shows it as active rather than retired, consider holding the case study until retirement to stay clear of HTB spoiler rules.