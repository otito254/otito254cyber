# Antenna Pointing :  Proof of Concept

**Challenge:** Antenna Pointing (Satellite)
**Target:** `154.57.164.73:42234` (TCP)
**Flag:** `HTB{k33p_p01nt1ng_th47_ant3nn4!}`
**Status:** SOLVED

---

## 1. What this PoC demonstrates

A Python solver that connects to the HTB Antenna Pointing TCP service, parses each round's satellite TLE and ground-station coordinates, predicts the next contact window (elevation ≥ 30°), and submits 60 one-second `altitude:azimuth` pairs until the service returns the flag.

---

## 2. Prerequisites

```bash
pip install skyfield --break-system-packages
```

No other dependencies (standard library only: `socket`, `re`, `sys`, `datetime`).

---

## 3. The solver

File: `/home/scop/.hermes/cache/scratch/htb-antenna/full_solver.py`

```python
#!/usr/bin/env python3
"""
HTB "Antenna Pointing" full solver.
For each round: parse TLE + station, find next rise above 30 deg, sample
alt:az at each whole second of the first minute starting at the first whole
second strictly above 30 deg (floor(rise)+1s). Retries the whole connection
until all rounds clear and the flag is returned.
"""

import socket
import re
import sys
import time
from datetime import timedelta

from skyfield.api import load, EarthSatellite, wgs84

HOST = "154.57.164.73"
PORT = 42234
MIN_ELEV = 30.0
MAX_ATTEMPTS = 25


def parse_challenge(text):
    m = re.search(r'(1 \d{5}U .+\n2 \d{5} .+)', text)
    if not m:
        return None, None, None
    lines = m.group(1).strip().split('\n')
    st = re.search(r'\(Lat,Long\):\s*([-\d.]+),\s*([-\d.]+)', text)
    if not st:
        return None, None, None
    return lines[0].strip(), lines[1].strip(), (float(st.group(1)), float(st.group(2)))


def compute_pointing(tle1, tle2, lat, lon):
    ts = load.timescale(builtin=True)
    sat = EarthSatellite(tle1, tle2, "SAT", ts)
    station = wgs84.latlon(lat, lon)
    now = ts.now()
    end = ts.from_datetime(now.utc_datetime() + timedelta(hours=24))
    times, events = sat.find_events(station, now, end, altitude_degrees=MIN_ELEV)
    rises = [t for t, e in zip(times, events) if e == 0]
    if not rises:
        return None
    rise = rises[0]
    # First whole second strictly above 30 deg: floor(rise) + 1 second.
    start = rise.utc_datetime().replace(microsecond=0) + timedelta(seconds=1)
    diff = sat - station
    pairs = []
    for k in range(60):
        t = ts.from_datetime(start + timedelta(seconds=k))
        alt, az, _ = diff.at(t).altaz()
        pairs.append(f"{alt.degrees:.4f}:{az.degrees % 360.0:.4f}")
    return " ".join(pairs)


def recv_until(sock, marker, buf, timeout=40):
    sock.settimeout(timeout)
    while marker not in buf:
        try:
            chunk = sock.recv(4096)
        except socket.timeout:
            break
        if not chunk:
            break
        buf += chunk
    return buf


def run_once():
    sock = socket.create_connection((HOST, PORT), timeout=30)
    buf = b""
    try:
        for round_num in range(1, 12):
            buf = recv_until(sock, b"Where will it be next?>", buf, timeout=60)
            text = buf.decode(errors='ignore')
            if "HTB{" in text:
                return re.search(r'HTB\{[^}]+\}', text).group(0)
            tle1, tle2, station = parse_challenge(text)
            if not tle1:
                return None
            ans = compute_pointing(tle1, tle2, *station)
            if ans is None:
                return None
            sock.sendall((ans + "\n").encode())
            buf = b""
            buf = recv_until(sock, b"Where will it be next?>", buf, timeout=60)
            resp = buf.decode(errors='ignore')
            if "HTB{" in resp:
                return re.search(r'HTB\{[^}]+\}', resp).group(0)
            if "Incorrect" in resp or "Deviation" in resp:
                print(f"  round {round_num}: rejected", file=sys.stderr)
                return None
            print(f"  round {round_num}: accepted", file=sys.stderr)
    finally:
        sock.close()
    return None


def main():
    load.timescale(builtin=True)  # warm up ephemeris
    for attempt in range(1, MAX_ATTEMPTS + 1):
        print(f"=== attempt {attempt} ===", file=sys.stderr)
        flag = run_once()
        if flag:
            print(f"\n*** FLAG: {flag} ***\n")
            return flag
        time.sleep(0.5)
    print("No flag obtained after max attempts.", file=sys.stderr)
    return None


if __name__ == "__main__":
    main()
```

---

## 4. How to run

```bash
cd /home/scop/.hermes/cache/scratch/htb-antenna
python3 full_solver.py
```

The solver warms up the Skyfield ephemeris, then attempts connections. Each attempt opens one TCP connection and solves rounds sequentially until acceptance or rejection. On rejection it reconnects (new random TLE/station) and retries, up to 25 attempts.

---

## 5. Sample execution

```
=== attempt 1 ===
  round 1: accepted
  round 2: accepted

*** FLAG: HTB{k33p_p01nt1ng_th47_ant3nn4!} ***
```

Both rounds accepted on the first connection; the flag was returned by the TCP service after the final round.

---

## 6. Example output payload

A single submission line (60 pairs, truncated here for readability):

```
29.9944:344.4178 30.0111:344.9730 30.0251:345.5288 30.0364:345.9986 ...
```

Each pair is `altitude:azimuth` with 4 decimal places, azimuth normalized to `[0, 360)`.

---

## 7. Verification

- Flag captured from live service: `HTB{k33p_p01nt1ng_th47_ant3nn4!}`
- Solver executed successfully against `154.57.164.73:42234`
- Output format matches the banner's example (`alt:az`, 4 decimals, space-separated, 60 values)

---

## 8. Companion documentation

- RUNBOOK.md :  operational procedure
- EXECUTIVE_REPORT.md :  management summary
- WRITEUP.md :  technical deep-dive
