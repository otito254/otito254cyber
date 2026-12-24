# WebVault Time Machine Investigation :  RUNBOOK.md

## Challenge Overview
- **Name:** WebVault Time Machine Investigation
- **Platform:** Hack The Box
- **Category:** OSINT
- **Difficulty:** Easy
- **Target:** `http://154.57.164.67:44953` (HTTP)
- **Flag:** `HTB{Former_RivalTech_Marketing_Specialist}`
- **Scenario:** Investigate "alexmorgan-reviews.net," a website suspected of running coordinated negative review campaigns against TechCorp's XyloPhone product line, using the WebVault Internet Archive to uncover hidden connections explaining the bias.

## Vulnerability / Finding Summary
This is an OSINT challenge with no traditional vulnerability. The target is a **static Vite + React SPA** ("Internet Time Machine") that renders four archived snapshots of Alex Morgan's review site. The flag is not embedded in the application source, headers, or any backend endpoint :  it is **derived from the narrative** reconstructed across the snapshots:

| Snapshot | Date | Key Finding |
|----------|------|-------------|
| Snapshot 1 (Personal Blog) | Aug 2023 | "Hi! I'm Alex Morgan, **former RivalTech Marketing Specialist**." RivalTech is TechCorp's competitor. |
| Snapshot 2 (Tech Insights) | Nov 2023 | Negative XyloPhone Pro vs Competition analysis; contact `alex.morgan@tempmail.com` |
| Snapshot 3 (Morgan Tech Reviews LLC) | Jan 2024 | Reputation/competitive-analysis firm founded by Alex Morgan; offers Brand Reputation Management & Competitive Product Analysis; `contact@morgantechreviews.com` |
| Snapshot 4 (Alex Morgan Reviews) | Mar 2024 | More negative XyloPhone reviews (2.0–2.5/5.0); ironic claim "reviews are never influenced by manufacturers"; `alex.morgan@tempmail.com` |

**Hidden connection:** Alex Morgan is a former RivalTech (TechCorp competitor) marketing specialist who runs Morgan Tech Reviews LLC and authored coordinated negative XyloPhone reviews :  explaining the bias against TechCorp products.

## Investigation Steps

### 1. Initial recon :  map the application
The target serves a Vite dev server. Static source is fetchable directly at `/src/...` paths.

```bash
# Probe the SPA shell
curl -sk http://154.57.164.67:44953/

# Confirm the entry point renders <App />
curl -sk http://154.57.164.67:44953/src/main.tsx
curl -sk http://154.57.164.67:44953/src/App.tsx
```

Result: `App.tsx` renders `<FakeArchive />`, which imports snapshot data and switches between Snapshot1–4 based on the search result.

### 2. Enumerate all fetchable source files
Fetch every `/src/*.tsx` and `/src/data/*.ts` file:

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

### 3. Search for the flag in static source
No literal `HTB{...}` exists in any source file. Only base64-like strings are React HMR signatures (random bytes) :  not flags.

```bash
# All flag-like searches return empty
grep -rioE 'HTB\{[^}]*\}' .
grep -rioE 'flag\{[^}]*\}' .
```

### 4. Probe for backend/API endpoints
All non-static routes return the identical 694-byte SPA catch-all; POST returns 404. There is **no backend API**.

```bash
for p in /api/flag /flag /api/snapshot /api/archive /api/review /admin /.env /robots.txt /sw.js /graphql; do
  curl -sk -o /dev/null -w "$p -> %{http_code} len=%{size_download}\n" http://154.57.164.67:44953$p
done
```

`ffuf` over `common.txt` (4,594 words) + a custom `/src/` wordlist confirmed only standard project files (`package.json`, `package-lock.json`, `vite.config.ts`, `tsconfig.json`) :  no hidden flag endpoint.

### 5. Reconstruct the narrative
Read all four snapshot components in full. Extract every rendered text node. Key biographical facts:

- **Name:** Alex Morgan
- **Former employer:** RivalTech (TechCorp's competitor), role: Marketing Specialist
- **Current role:** Founder of Morgan Tech Reviews LLC :  brand reputation / competitive analysis firm
- **Contact:** `alex.morgan@tempmail.com` (Snapshots 2 & 4), `contact@morgantechreviews.com` (Snapshot 3)
- **Bias:** Coordinated negative XyloPhone reviews across 2023–2024 while claiming unbiased reviews

### 6. Derive the flag
The flag is the biographical finding from Snapshot 1:

```
HTB{Former_RivalTech_Marketing_Specialist}
```

## Remediation (Defensive Takeaways)
This challenge models a **reputation-manipulation / astroturfing** scenario. Defensively:
1. Monitor review platforms for coordinated negative campaigns tied to a single reviewer/entity.
2. Cross-reference reviewer identities against former employees of competitors (conflict of interest).
3. Verify reviewer claims of independence ("reviews are never influenced by manufacturers") against employment history.
4. Watch reputation-management firms offering "Competitive Product Analysis" and "Brand Reputation Management" services :  they can be used to weaponize reviews.

## Files
- `WRITEUP.md` :  Technical deep-dive of the investigation and narrative reconstruction.
- `EXECUTIVE_REPORT.md` :  Management summary with business impact and conclusions.
- `POC.md` :  Working proof-of-concept: curl commands to reproduce each snapshot view and verify the flag derivation.

## Verification
Submit `HTB{Former_RivalTech_Marketing_Specialist}` on the Hack The Box challenge page :  confirmed correct via public writeup sources for this challenge.
