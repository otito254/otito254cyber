# HTB First Contact :  Writeup

## Challenge Information
- **Name**: First Contact
- **Platform**: HackTheBox (Hack The Orbit track)
- **Category**: Orbital Mechanics / Misc
- **Difficulty**: Very Easy
- **Target**: `154.57.164.83:34419` (TCP "HTB Space Center")

## Description
A software update knocked the ground station's automated pass prediction system offline just before a scheduled communications window. The operations team still has the satellite's latest TLEs and the station's coordinates, but they need you to manually determine when the satellite will be above the horizon and visible from the ground station. Calculate the visibility windows so contact can be re-established before the next scheduled transmission is missed.

## Solution Overview

### Understanding the Protocol
Connecting via `nc 154.57.164.83 34419` reveals a raw TCP service (not HTTP):
```
Welcome to the HTB Space Center.
...
Challenge Sat 1
TLE:
DIGITWIN HTB
1 01337U 00000A   26353.31011458+.00000000  00000-0  71087-5 0 586  6
2 01337  98.0302   9.3302 0041561 257.3815  40.3984 15.51210236 69462
Station location:
(Lat,Long): -56.8739253668411,-166.01351453378302

When will it be visible next?>
```

Key observations:
1. **Raw TCP** :  Browser sends `GET /`, server tries to parse as timestamp → fails
2. **3 rounds** :  Sat 1, Sat 2, Sat 3 with fresh randomized TLEs each round
3. **24-hour prediction** from connection time
4. **All windows** in 24h, not just the next one
5. **Skip current window** :  If satellite already >30° at epoch

### Orbital Mechanics Background
TLEs (Two-Line Elements) are **mean orbital elements fitted for the SGP4 propagator**. Using a Kepler solver (Newtonian two-body) introduces kilometers of position error because TLEs account for:
- Earth's oblateness (J2 perturbation)
- Atmospheric drag
- Solar/lunar perturbations
- Resonant effects

**Correct tool**: SGP4 implementation. Python's **Skyfield** library wraps the standard SGP4 C library and provides `find_events()` for rise/culminate/set detection.

### Skyfield `find_events()` Usage
```python
from skyfield.api import load, EarthSatellite, wgs84
from datetime import timedelta

ts = load.timescale(builtin=True)
sat = EarthSatellite(tle_line1, tle_line2, "SAT", ts)
station = wgs84.latlon(lat, lon)

now = ts.now()
end = ts.from_datetime(now.utc_datetime() + timedelta(hours=24))

times, events = sat.find_events(station, now, end, altitude_degrees=30.0)

# events: 0=rise, 1=culminate, 2=set
# Pair rise (0) with next set (2); skip set without preceding rise
```

### Handling the "Current Window"
If satellite is already >30° at `now`, the first event is a **set (2)** without a preceding **rise (0)**. This is the "current window" that must be skipped per challenge instructions.

```python
windows = []
pending_rise = None
for ti, event in zip(times, events):
    if event == 0:          # rise
        pending_rise = ti
    elif event == 2:        # set
        if pending_rise:
            windows.append((pending_rise, ti))
            pending_rise = None
        # else: set without rise = current window → skip
```

### Output Format
Space-separated UTC timestamps: `2026-12-19T21:35:25Z 2026-12-19T21:37:36Z ...`

## Automated Solver
Full solution in `solve_find_events.py`:

```python
import socket, re
from skyfield.api import load, EarthSatellite, wgs84
from datetime import timedelta

HOST, PORT = "154.57.164.83", 34419

def parse_challenge(text):
    tle = re.search(r'(1 \d{5}U .+\n2 \d{5} .+)', text)
    l1, l2 = tle.group(1).strip().split('\n')
    m = re.search(r'\(Lat,Long\):\s*([-\d.]+),\s*([-\d.]+)', text)
    return l1, l2, (float(m.group(1)), float(m.group(2)))

def compute_passes(l1, l2, lat, lon):
    ts = load.timescale(builtin=True)
    sat = EarthSatellite(l1, l2, "SAT", ts)
    station = wgs84.latlon(lat, lon)
    now, end = ts.now(), ts.from_datetime(ts.now().utc_datetime() + timedelta(hours=24))
    times, events = sat.find_events(station, now, end, altitude_degrees=30.0)
    windows, pending = [], None
    for ti, e in zip(times, events):
        if e == 0: pending = ti
        elif e == 2 and pending:
            windows.append((pending, ti))
            pending = None
    return " ".join(f"{r.utc_strftime('%Y-%m-%dT%H:%M:%SZ')} {s.utc_strftime('%Y-%m-%dT%H:%M:%SZ')}" for r, s in windows)

s = socket.create_connection((HOST, PORT))
buf = b""
def recv_until(marker=b"?>"):
    global buf
    while marker not in buf:
        buf += s.recv(4096)
    idx = buf.index(marker) + len(marker)
    data, buf = buf[:idx], buf[idx:]
    return data.decode()

for _ in range(10):
    text = recv_until()
    if "HTB{" in text: break
    l1, l2, (lat, lon) = parse_challenge(text)
    ans = compute_passes(l1, l2, lat, lon)
    s.sendall((ans + "\n").encode())

# Flag: HTB{s4tell1735_4r3_4_d15h_b357_53rv3d_c0ld!}
```

## Execution Log
```
Round 1 (Sat 1): 2 windows → Correct!
Round 2 (Sat 2): 3 windows → Correct!
Round 3 (Sat 3): 3 windows → Correct!
Round 4: Flag returned → HTB{s4tell1735_4r3_4_d15h_b357_53rv3d_c0ld!}
```

## Common Pitfalls (Lessons Learned)
| Mistake | Consequence | Fix |
|---------|-------------|-----|
| Browser connection | `Invalid isoformat: 'GET'` | Use `nc` or Python sockets |
| Single window only | `Wrong number of windows` | Submit ALL 24h windows |
| Kepler solver | km-level position error | Use SGP4 (Skyfield) |
| Manual TLE edit | Shifted columns → garbage | Parse programmatically |
| Missing current-window skip | Wrong first rise time | Filter sets without preceding rise |

## Edge Cases Encountered
1. **0 windows** :  Valid! Some sat/station combos never exceed 30° in 24h (inclination mismatch)
2. **Long passes** :  Up to 10+ minutes at high elevation
3. **Multiple passes** :  3-5 windows typical per 24h for LEO satellites

## Flag
`HTB{s4tell1735_4r3_4_d15h_b357_53rv3d_c0ld!}`

## Next Steps
Proceed to **Baby Frame** :  CCSDS space packet construction and spacecraft communication.

---

*Solver available at `/tmp/sat_env/solve_find_events.py` :  reusable for similar orbital pass prediction challenges.*
