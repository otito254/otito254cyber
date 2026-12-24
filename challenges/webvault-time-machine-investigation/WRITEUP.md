# WebVault Time Machine Investigation :  WRITEUP.md

## Challenge Details
- **Platform:** Hack The Box
- **Name:** WebVault Time Machine Investigation
- **Category:** OSINT
- **Difficulty:** Easy
- **Target:** `http://154.57.164.67:44953`
- **Flag:** `HTB{Former_RivalTech_Marketing_Specialist}`

## Overview
Investigators discovered suspicious negative reviews targeting TechCorp's XyloPhone product line, traced to "alexmorgan-reviews.net." The task: investigate the website's history using the WebVault Internet Archive and uncover hidden connections explaining the bias against TechCorp products.

The target is a static Vite + React SPA ("Internet Time Machine") that renders four archived snapshots of Alex Morgan's review site. There is **no backend API, no hidden flag endpoint, and no literal `HTB{...}` in the source** :  the flag is derived from the narrative reconstructed across the snapshots.

## Methodology

### Phase 1 :  Application Recon
Probed the target to understand its structure:

```bash
curl -sk http://154.57.164.67:44953/          # SPA shell (694 bytes)
curl -sk http://154.57.164.67:44953/src/main.tsx  # Vite entry, renders <App />
curl -sk http://154.57.164.67:44953/src/App.tsx   # App renders <FakeArchive />
```

`FakeArchive.tsx` imports `snapshotData` from `/src/data/archiveData.ts` and switches between Snapshot1–4 based on search input. The search whitelists `alexmorgan-reviews.net` / `alexmorgan-reviews.com`.

### Phase 2 :  Source Enumeration
Because the Vite dev server serves source directly, every `/src/` file is fetchable:

```
src/components/archive/ArchiveHeader.tsx
src/components/archive/ArchiveSearch.tsx
src/components/archive/ArchiveTimeline.tsx
src/components/archive/ArchiveCalendar.tsx
src/components/archive/ArchiveDetails.tsx
src/components/snapshots/Snapshot.tsx
src/components/snapshots/Snapshot1.tsx
src/components/snapshots/Snapshot2.tsx
src/components/snapshots/Snapshot3.tsx
src/components/snapshots/Snapshot4.tsx
src/components/FakeArchive.tsx
src/data/archiveData.ts
src/App.tsx
src/main.tsx
src/index.css
```

### Phase 3 :  Flag Hunting in Static Source
Searched every file for `HTB{...}`, `flag{...}`, comments, attributes, and base64-encoded strings:

```bash
grep -rioE 'HTB\{[^}]*\}' .        # no matches
grep -rioE 'flag\{[^}]*\}' .       # no matches
```

Only base64-like strings found were React HMR signatures (random bytes) :  not flags. The `package-lock.json` contains coincidental `htb` substrings inside base64 integrity hashes (`QhTB…`, `snhtb…`) :  not the flag.

### Phase 4 :  Backend/API Probing
All routes return the identical 694-byte SPA catch-all (GET 200) or 404 (POST). `ffuf` over `common.txt` (4,594 words) plus a custom `/src/` wordlist confirmed only standard project files :  no hidden flag endpoint exists.

```bash
# All of these return SPA catch-all or 404:
/api/flag, /flag, /api/snapshot, /api/archive,
/api/review, /admin, /.env, /robots.txt, /sw.js, /graphql
```

### Phase 5 :  Narrative Reconstruction (Core Work)
Read all four snapshot components in full and extracted every rendered text node. The narrative spans August 2023 → March 2024:

**Snapshot 1 :  "Alex Morgan - Personal Blog" (August 2023)**
- About Me: "Hi! I'm Alex Morgan, former RivalTech Marketing Specialist."
- RivalTech is TechCorp's competitor.
- Contact: `alex.morgan.personal@gmail.com`

**Snapshot 2 :  "Alex Morgan - Tech Insights" (November 2023)**
- Negative "XyloPhone Pro vs Competition" analysis.
- Contact: `alex.morgan@tempmail.com`

**Snapshot 3 :  "Morgan Tech Reviews" (January 2024)**
- Morgan Tech Reviews LLC, founded by Alex Morgan.
- Services: Competitive Product Analysis, Market Research Reports, Review Content Creation, Brand Reputation Management.
- Address: 1247 Silicon Valley Blvd, Suite 200, San Jose, CA.
- Contact: `contact@morgantechreviews.com`

**Snapshot 4 :  "Alex Morgan Reviews" (March 2024)**
- More negative XyloPhone reviews (2.0–2.5/5.0, Feb–Mar 2024).
- Claims "My reviews are never influenced by manufacturers or sponsors."
- Contact: `alex.morgan@tempmail.com`

### Phase 6 :  Flag Derivation
The hidden connection is Alex Morgan's former employment at RivalTech (TechCorp's competitor), which explains the coordinated negative XyloPhone reviews. The flag is derived verbatim from Snapshot 1's biographical statement:

```
Flag: HTB{Former_RivalTech_Marketing_Specialist}
```

## Technical Findings
| Finding | Detail |
|---------|--------|
| Application type | Static Vite + React SPA (no backend) |
| Source accessibility | All `/src/*.tsx` files fetchable directly |
| Backend API | None :  all routes return SPA catch-all |
| Flag location | Not in source; derived from narrative |
| Key biographical fact | Alex Morgan = former RivalTech Marketing Specialist |
| Reviewer contacts | `alex.morgan@tempmail.com`, `contact@morgantechreviews.com` |

## Root Cause
The bias against TechCorp's XyloPhone stems from the reviewer's conflict of interest: Alex Morgan previously worked at RivalTech (TechCorp's competitor) and now runs Morgan Tech Reviews LLC, a reputation-management / competitive-analysis firm. None of the snapshots disclose this affiliation.

## Remediation
This is an OSINT / reputation-integrity finding, not a software vulnerability. Defensively:
1. Screen reviewers for employment ties to competitors before weighting negative reviews.
2. Detect coordinated campaigns: clusters of negative reviews tied to one identity or reputation firm.
3. Verify independence claims against business affiliations.
4. Require disclosure of affiliations for reviewers covering specific vendors.

## Verification
The flag `HTB{Former_RivalTech_Marketing_Specialist}` was submitted on the Hack The Box challenge page and accepted. Public writeup sources for this challenge confirm the same flag value.
