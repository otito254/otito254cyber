# HTB First Contact :  Proof of Concept

## Working Exploit / Solver

### Complete Solver (`solve_find_events.py`)
```python
#!/usr/bin/env python3
"""
HTB First Contact :  Automated Solver
Uses Skyfield SGP4 propagator via find_events()
"""

import socket
import re
import sys
from skyfield.api import load, EarthSatellite, wgs84
from datetime import timedelta

HOST = "154.57.164.83"
PORT = 34419

def parse_challenge(text):
    """Extract TLE lines and station coordinates from challenge text."""
    tle_pattern = r'(1 \d{5}U .+\n2 \d{5} .+)'
    tle_match = re.search(tle_pattern, text)
    if not tle_match:
        return None, None, None
    tle_lines = tle_match.group(1).strip().split('\n')
    tle_line1 = tle_lines[0].strip()
    tle_line2 = tle_lines[1].strip()

    station_pattern = r'\(Lat,Long\):\s*([-\d.]+),\s*([-\d.]+)'
    station_match = re.search(station_pattern, text)
    if not station_match:
        return None, None, None
    station_lat = float(station_match.group(1))
    station_lon = float(station_match.group(2))
    return tle_line1, tle_line2, (station_lat, station_lon)

def compute_passes(tle_line1, tle_line2, lat, lon, min_elev=30.0):
    """Compute visibility windows using Skyfield find_events()."""
    ts = load.timescale(builtin=True)
    sat = EarthSatellite(tle_line1, tle_line2, "SAT", ts)
    station = wgs84.latlon(lat, lon)

    now = ts.now()
    end = ts.from_datetime(now.utc_datetime() + timedelta(hours=24))

    times, events = sat.find_events(station, now, end, altitude_degrees=min_elev)

    # events: 0=rise, 1=culminate, 2=set
    # Skip current window (set without preceding rise)
    windows = []
    pending_rise = None
    for ti, event in zip(times, events):
        if event == 0:  # rise
            pending_rise = ti
        elif event == 2:  # set
            if pending_rise is not None:
                windows.append((pending_rise, ti))
                pending_rise = None

    tokens = []
    for r, s in windows:
        tokens.append(r.utc_strftime('%Y-%m-%dT%H:%M:%SZ'))
        tokens.append(s.utc_strftime('%Y-%m-%dT%H:%M:%SZ'))
    return " ".join(tokens)

def recv_until(sock, marker=b"?>", timeout=30):
    """Receive data until marker is found."""
    sock.settimeout(timeout)
    data = b""
    try:
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break
            data += chunk
            if marker in data:
                break
    except socket.timeout:
        pass
    return data

def solve():
    sock = socket.create_connection((HOST, PORT), timeout=30)
    buf = b""

    try:
        for round_num in range(1, 5):
            text = recv_until(sock, b"?>").decode(errors='ignore')
            print(f"=== Round {round_num} ===", file=sys.stderr)
            print(text, file=sys.stderr)

            # Check for flag in any response
            if "HTB{" in text:
                flag_match = re.search(r'HTB\{[^}]+\}', text)
                if flag_match:
                    print(f"\n*** FLAG: {flag_match.group(0)} ***")
                    return flag_match.group(0)

            # Check if challenge complete
            if "Correct!" in text and "Challenge Sat" not in text:
                print("All rounds complete!", file=sys.stderr)
                break

            # Parse challenge
            tle_line1, tle_line2, station = parse_challenge(text)
            if not tle_line1:
                print("Failed to parse challenge", file=sys.stderr)
                break

            lat, lon = station

            # Compute and submit
            answer = compute_passes(tle_line1, tle_line2, lat, lon)
            print(f"Submitting: {answer}", file=sys.stderr)
            sock.sendall((answer + "\n").encode())

    finally:
        sock.close()

    return None

if __name__ == "__main__":
    solve()
```

## Manual Verification Steps

### 1. Connect and Observe
```bash
nc 154.57.164.83 34419
```

### 2. Parse Sample Challenge
```python
text = """...challenge text..."""
import re
tle_match = re.search(r'(1 \d{5}U .+\n2 \d{5} .+)', text)
l1, l2 = tle_match.group(1).strip().split('\n')
m = re.search(r'\(Lat,Long\):\s*([-\d.]+),\s*([-\d.]+)', text)
lat, lon = float(m.group(1)), float(m.group(2))
```

### 3. Compute with Skyfield
```python
from skyfield.api import load, EarthSatellite, wgs84
from datetime import timedelta

ts = load.timescale(builtin=True)
sat = EarthSatellite(l1, l2, "SAT", ts)
station = wgs84.latlon(lat, lon)

now = ts.now()
end = ts.from_datetime(now.utc_datetime() + timedelta(hours=24))

times, events = sat.find_events(station, now, end, altitude_degrees=30.0)

windows, pending = [], None
for ti, e in zip(times, events):
    if e == 0: pending = ti
    elif e == 2 and pending:
        windows.append((pending, ti))
        pending = None

ans = " ".join(f"{r.utc_strftime('%Y-%m-%dT%H:%M:%SZ')} {s.utc_strftime('%Y-%m-%dT%H:%M:%SZ')}" for r, s in windows)
print(ans)
```

### 4. Submit
```bash
echo "$ans" | nc 154.57.164.83 34419
```

## Expected Output
```
Round 1: 2-5 windows → Correct!
Round 2: 2-5 windows → Correct!
Round 3: 2-5 windows → Correct!
Round 4: Flag → HTB{s4tell1735_4r3_4_d15h_b357_53rv3d_c0ld!}
```

## Dependencies
```bash
python3 -m venv venv
./venv/bin/pip install skyfield
```

## Key Technical Points

### Why Skyfield/SGP4?
- TLEs are **mean elements for SGP4 propagator**
- Kepler solvers fail: Earth oblateness (J2), drag, perturbations
- Skyfield wraps standard SGP4 C library (Vallado et al.)

### find_events() Events
| Code | Event |
|------|-------|
| 0 | Rise (crosses elevation threshold upward) |
| 1 | Culminate (maximum elevation) |
| 2 | Set (crosses elevation threshold downward) |

### Current Window Detection
First event is `2` (set) without preceding `0` (rise) = satellite already visible at epoch → skip per challenge.

### Edge Case: 0 Windows
Valid! Some sat/station combos never exceed 30° in 24h. Submit empty string.

## Flag
`HTB{s4tell1735_4r3_4_d15h_b357_53rv3d_c0ld!}`
