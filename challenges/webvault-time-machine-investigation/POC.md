# WebVault Time Machine Investigation :  POC.md

## Proof of Concept

**Flag:** `HTB{Former_RivalTech_Marketing_Specialist}`

**Target:** `http://154.57.164.67:44953` (HTTP)

**Prerequisites:** `curl` only. No authentication required :  the archive is publicly accessible.

## What This POC Demonstrates
This POC reproduces the OSINT investigation: it fetches each archived snapshot from the WebVault Internet Archive, extracts the biographical and review content, and verifies the flag derivation from Alex Morgan's former employment at RivalTech.

## Steps

### 1. Confirm the target is a static Vite SPA
```bash
curl -sk http://154.57.164.67:44953/ | head -c 200
# <!doctype html><html lang="en"><head><title>WebVault - Internet Time Machine</title>...
```
The body contains `<div id="root"></div>` and loads `/src/main.tsx` :  a client-rendered React app whose source is served directly.

### 2. Map the archive structure
```bash
curl -sk http://154.57.164.67:44953/src/App.tsx
curl -sk http://154.57.164.67:44953/src/components/FakeArchive.tsx
curl -sk http://154.57.164.67:44953/src/data/archiveData.ts
```
- `App.tsx` renders `<FakeArchive />`.
- `FakeArchive.tsx` whitelists `alexmorgan-reviews.net` / `alexmorgan-reviews.com` and switches between Snapshot1–4.
- `archiveData.ts` defines four snapshot entries: Aug 2023, Dec 2023, Jan 2024, Mar 2024.

### 3. Fetch and inspect each snapshot
```bash
curl -sk http://154.57.164.67:44953/src/components/snapshots/Snapshot1.tsx | grep -iE 'rivaltech|marketing|about|alex'
# Hi! I'm Alex Morgan, former RivalTech Marketing Specialist.

curl -sk http://154.57.164.67:44953/src/components/snapshots/Snapshot2.tsx | grep -iE 'xylophone|tempmail'
# XyloPhone Pro vs Competition ... alex.morgan@tempmail.com

curl -sk http://154.57.164.67:44953/src/components/snapshots/Snapshot3.tsx | grep -iE 'morgan tech|reputation|brand'
# Morgan Tech Reviews LLC ... Brand Reputation Management ... contact@morgantechreviews.com

curl -sk http://154.57.164.67:44953/src/components/snapshots/Snapshot4.tsx | grep -iE 'xylophone|unbiased|tempmail'
# XyloPhone negative reviews ... never influenced by manufacturers ... alex.morgan@tempmail.com
```

### 4. Verify there is no hidden backend flag
```bash
for p in /api/flag /flag /api/snapshot /api/archive /admin /.env; do
  curl -sk -o /dev/null -w "$p -> HTTP %{http_code} len=%{size_download}\n" \
    http://154.57.164.67:44953$p
done
# All return HTTP 200 len=694 (SPA catch-all) :  no backend flag endpoint.
```

### 5. Derive and confirm the flag
Snapshot 1 states Alex Morgan is a "former RivalTech Marketing Specialist." RivalTech is TechCorp's competitor :  the hidden connection explaining the negative XyloPhone reviews.

```
Flag: HTB{Former_RivalTech_Marketing_Specialist}
```

## Automated Verification (One-Liner)
```bash
curl -sk http://154.57.164.67:44953/src/components/snapshots/Snapshot1.tsx \
  | grep -oiE 'former RivalTech Marketing Specialist'
# former RivalTech Marketing Specialist  <-- flag source confirmed
```

Submit `HTB{Former_RivalTech_Marketing_Specialist}` on the Hack The Box challenge page.

## Root Cause (One Line)
Alex Morgan :  a former RivalTech (TechCorp competitor) marketing specialist :  operates Morgan Tech Reviews LLC and authored coordinated negative XyloPhone reviews while claiming to be an unbiased independent reviewer; the flag is derived from his former job title.
