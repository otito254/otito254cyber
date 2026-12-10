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
| This repository | 19 | 38 | Current. Scaffold added 7 December 2026, pushed as 0a9cc79; Akerva added the same day, pushed as 40c1106. |
| Deployed site | 19 | 38 | Current. Scaffold deployed 7 December 2026: `case-studies/scaffold.html` and the three documents return 200 at 14100, 13507, 22839 and 9971 bytes, and the status panel reads 19 machines and 38 flags. XO XO Exploit deployed 9 December 2026: `case-studies/xo-xo-exploit.html` (9854 bytes), `docs/xo-xo-exploit-writeup.md` (11572) and `docs/xo-xo-exploit-poc.py` (4148) return 200, and the landing page carries the `01c / Challenges` card. |
| Profile README | 19 | 38 | Current. Scaffold entry and counters pushed 7 December 2026 (profile repo at 2eeff89); Akerva entry pushed as 52c3f58. Both confirmed by reading the raw file back from `main`. XO XO entry pushed as b92d1dc; the raw README was read back and shows the web-challenge status row and the case study entry. |
| Fortress track, status panel and profile README | n/a | 8 / 8 | Current. Akerva added 7 December 2026 as its own track: a Fortress is not a machine and its eight flags are not user/root pairs, so the machine and machine-flag counters do not move. The deployed case study and all seven documents return 200 at their local byte sizes (14873, 7034, 20496, 3394, 3944, 13461, 23955, 16480), the status panel carries the fortress row, the current-focus row reads Fortress chains, and the raw profile README shows the fortress row and the entry. |
| Web challenges track, case study and profile entry | n/a | 2 | Current. XO XO Exploit (9 December 2026) and Dark Embargo (10 December 2026) are two single-flag web challenges, not machines, so the machine and user/root counters do not move. The deployed case study, writeup and PoC return 200 at 12018, 8237 and 15736 bytes; the landing page carries the 01c / Challenges card with both entries; and the raw profile README at 253b01d shows the 2 / 2 status row and the Dark Embargo entry. Site commit ce7be52; profile commit 253b01d. |
| Reversing challenges track, case study and profile entry | n/a | 1 | Current. SpookyPass added 9 December 2026 as a single-flag reversing track; one Very Easy reversing challenge, not a machine, so the machine and user/root counters do not move. The deployed case study, writeup and PoC return 200 at 8730, 8318 and 1800 bytes, the landing page carries the `01d / Reversing` card, and the raw profile README at 6d89d68 shows the status row and the entry. |
| Pwn challenges track, case study and profile entry | n/a | 1 | Current. True Length added 10 December 2026 as a single-flag pwn track; one Medium pwn challenge, not a machine, so the machine and user/root counters do not move. The deployed case study, writeup and PoC return 200 at 10364, 6115 and 4974 bytes, the landing page carries the `01e / Pwn` card, and the raw profile README at bd662eb shows the status row and the entry. |
| Hardware challenges track, case study and profile entry | n/a | 1 | Current. GroundControl added 10 December 2026 as a single-flag hardware track; one Medium Hardware challenge, not a machine, so the machine and user/root counters do not move. The deployed case study, writeup and PoC return 200 at 11939, 11432 and 6786 bytes, the landing page carries the `01f / Hardware` card, and the raw profile README at a1d7004 shows the status row and the entry. Site content commit 2ef528c; mobile overflow fix 6380764; profile commit a1d7004. The case study passes 375/768/1024/1440 with no horizontal scroll and with prefers-reduced-motion at 375. |
| Misc challenges track, case study and profile entry | n/a | 1 | Current. Phosphor Ghost added 10 December 2026 as a single-flag Misc track; one Medium Misc challenge, not a machine, so the machine and user/root counters do not move. The deployed case study, writeup and PoC return 200 at 8959, 3508 and 1695 bytes, the landing page carries the `01g / Misc` card, and the raw profile README at 64cb20e shows the status row and the entry. Site content commit e1708a8; profile commit 64cb20e. The case study passes 375/768/1024/1440 with no horizontal scroll and with prefers-reduced-motion at 375; submission through the logged-in browser session remains pending. |

All three also agree on the CTF track: 38 of 38 flags, 35,825 points, rank 1 for Try Out 1434. The web challenges track also agrees at two flags across the repository, the deployed case study and the profile entry. The reversing track also agrees at one flag. The pwn challenges track also agrees at one flag. The hardware track also agrees at one flag. The Misc track also agrees at one flag.

Akerva is kept on its own row for the same reason the CTF arena is: eight standalone flags in an HTB Fortress, with their own case study, writeup, PoC, runbook, technical report and stakeholder report.

## Sync checklist

When a new case study lands:

1. Add `case-studies/<box>.html` plus `docs/<box>-writeup.md` and `docs/<box>-poc.*`; add any assessment/report documents the track uses. Single-challenge tracks such as web, reversing, pwn and hardware use the writeup and PoC; machine engagements also carry assessment/report documents.
2. Bump the counters in `index.html` (machines pwned, flags captured) and add a card in the `#work` grid. A non-machine engagement, such as the Fortress, the CTF arena, a web challenge, a reversing challenge, a pwn challenge or a hardware challenge, gets its own card and status row instead of a machine or flag bump.
3. Update the case study list in `README.md` and the structure block.
4. Add the entry to the profile repo README and correct its status table.
5. Redeploy so the site matches the repository.
6. Record the deployment in `docs/public-presence.md` with the deployed file sizes and the profile commit SHA, after re-reading the live page and the raw profile README.
7. Point the marketing draft at the case study URL rather than the site root, then check any counters quoted in the post against the live page.

Steps 5 through 7 assume a working credential. This machine now pushes over SSH: the key at `~/.ssh/id_ed25519` is registered on the `otito254` account, so the site repository is pushed with `git push git@github.com:otito254/otito254cyber.git main` and the profile clone with `git push git@github.com:otito254/otito254.git HEAD`. No token is stored: `~/.git-credentials` is empty and the credential helper is inert without it. After the site push lands, wait for the Vercel build, then re-read the live status panel and the raw profile README before recording the deployment.

## Known gaps

- The profile repo is not cloned in this directory; edits to it are made on GitHub or through a throwaway clone in the scratch directory.
- HTTPS token authentication was attempted for the Scaffold publication and abandoned: the password prompt rejects account passwords, a fine-grained token requires its owner's username, and a value copied from a masked display stores `***` rather than a token. Pushes are made over SSH instead, which sidesteps all three.
- Spindle retirement could not be confirmed on 6 December 2026 because the machine page requires a logged in session. The case study carries no flag values and no credentials, so the content itself is safe to publish.
- Nimbus was published while the box may still be active. If the lab page shows it as active rather than retired, consider holding the case study until retirement to stay clear of HTB spoiler rules.
- DarkZeroReturns retirement could not be confirmed on 4 December 2026 because the machine page requires a logged in session. Its three social drafts are held until retirement; the resume bullets carry no chain detail and are safe to use.
- The writeup attributes the failed ticket forgery to RC4 being disabled domain wide on the strength of `KDC_ERR_ETYPE_NOSUPP` and the per domain AES salt mismatch. The estate's explicit cipher policy was not read, so treat that sentence as an inference from the failure modes rather than a quoted setting.
- Scaffold ran across two instances of the same host image: the first was retired mid-assessment, and the chain was re-run from the unauthenticated entry point on the second. The case study records the second run. The version comparison in the deployment service is the one gate that behaved identically on both, which is why the writeup states it as a property of the pipeline rather than of one host.
- Akerva arrived as a completed deliverable set from a separate session, not from an engagement run in this one. The published copies were re-checked here rather than re-executed: every published file was scanned against the private record for flag values (zero hits), the two Python files compile and the C file passes a syntax check, and the private flag file holds eight entries at mode 600. The live run is recorded by that session's own artifact (`poc/output/flags.txt`) and is reported as such.
