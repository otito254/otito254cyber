# HTB First Contact - Runbook

## Challenge Overview
- **Platform**: HackTheBox (Hack The Orbit track)
- **Category**: Orbital Mechanics / Misc
- **Difficulty**: Very Easy
- **Target**: `154.57.164.83:34419` (TCP service "HTB Space Center")
- **Flag**: `HTB{s4tell1735_4r3_4_d15h_b357_53rv3d_c0ld!}`

## Prerequisites
- Python 3.10+
- `skyfield` library (SGP4 propagator)
- Network access to target host/port

## Quick Start
```bash
python3 -m venv venv
./venv/bin/pip install skyfield
./venv/bin/python solve.py
```

## Solver Architecture

### Core Components
1. **TCP Client** - Persistent connection to challenge service
2. **TLE Parser** - Regex extraction of Two-Line Elements and station coordinates
3. **Orbital Propagator** - Skyfield `EarthSatellite.find_events()` with 30° elevation mask
4. **Response Builder** - Formats rise/set timestamps as space-separated UTC strings

### Key Technical Details
- **3 consecutive rounds** with freshly randomized TLEs per connection
- **24-hour prediction window** from current time
- **Elevation threshold**: 30° minimum
- **Output format**: `2026-12-19T21:35:25Z 2026-12-19T21:37:36Z ...` (space-separated rise/set pairs)
- **Flag delivery**: Returned by TCP service after 3rd correct round

## Skyfield Usage Pattern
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
# Skip current window (set without preceding rise)
windows = []
pending_rise = None
for ti, event in zip(times, events):
    if event == 0: pending_rise = ti
    elif event == 2 and pending_rise:
        windows.append((pending_rise, ti))
        pending_rise = None
```

## Common Pitfalls
| Issue | Solution |
|-------|----------|
| Submitting only 1 window | Submit ALL windows in 24h (space-separated) |
| Using Kepler solver instead of SGP4 | Use Skyfield's SGP4 implementation |
| Editing TLE manually | Fixed-column format; parse programmatically |
| Missing "current window" skip | Filter sets without preceding rise events |
| Browser connection | Raw TCP only; use `nc` or Python sockets |

## Verification
- Each round returns "Correct!" on success
- Flag format: `HTB{...}` appears in final TCP response
- Total 3 satellites (Sat 1, Sat 2, Sat 3) before flag

## File Locations
- Solver: `/tmp/sat_env/solve_find_events.py`
- Virtual env: `/tmp/sat_env/`
- Dependencies: `skyfield` (includes `sgp4`, `jplephem`, `numpy`)
