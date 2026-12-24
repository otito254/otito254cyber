# Antenna Pointing :  Technical Writeup

**Challenge:** Antenna Pointing (Satellite)
**Platform:** Hack The Box
**Difficulty:** Easy (4.3 / 10) · 260 XP
**Target:** `154.57.164.73:42234` (TCP)
**Flag:** `HTB{k33p_p01nt1ng_th47_ant3nn4!}`
**Status:** SOLVED

---

## 1. Challenge overview

The service is a TCP-based orbital tracking simulator. Upon connecting, it sends a welcome banner explaining the task:

> "Your tracker takes azimuth-elevation pairs as inputs. Input the satellite position in the sky, as space-separated altitude:azimuth pairs, for each second of the first minute of the next contact window (60 values), e.g.: 30.0228:335.3196 … Assume that a satellite is visible if it is above 30 degrees in the horizon."

Each round delivers:
- A TLE (Two-Line Element set) for a satellite named "DIGITWIN HTB"
- A ground station location as `(Lat, Long)`
- The prompt `Where will it be next?>`

The response must be exactly 60 space-separated `altitude:azimuth` pairs (4 decimal places), one pair per second for the first 60 seconds of the next contact window where elevation ≥ 30°. After all rounds clear, the service returns `HTB{...}`.

---

## 2. Reconnaissance

Connected with `nc` to capture the banner and confirm the expected format. The banner includes a worked example starting at `30.0228:335.3196` :  notably **not** `30.0000`, hinting that the first sample must be strictly above 30°, not exactly at the threshold.

Each connection generates a random TLE and station, so the solution must be fully automated and run inside a single persistent connection across multiple rounds.

---

## 3. Technical approach

### 3.1 Parsing

Two regexes extract the payload from each round's text:

```python
TLE:   r'(1 \d{5}U .+\n2 \d{5} .+)'
Station: r'\(Lat,Long\):\s*([-\d.]+),\s*([-\d.]+)'
```

### 3.2 Orbital prediction with Skyfield

```python
from skyfield.api import load, EarthSatellite, wgs84
from datetime import timedelta

ts = load.timescale(builtin=True)
sat = EarthSatellite(tle1, tle2, "SAT", ts)
station = wgs84.latlon(lat, lon)

now = ts.now()
end = ts.from_datetime(now.utc_datetime() + timedelta(hours=24))

times, events = sat.find_events(station, now, end, altitude_degrees=30.0)
# events: 0 = rise, 1 = culminate, 2 = set

rises = [t for t, e in zip(times, events) if e == 0]
rise = rises[0]  # start of next contact window
```

### 3.3 The sampling rule (key finding)

The checker samples at **whole-second boundaries strictly above 30°**. If the rise lands exactly on a second, `30.0000` is not "above" the threshold, so the first valid sample is one second later:

> **start = floor(rise_time) + 1 second**

Modes tested against the live service:

| Mode | Rule | Pass rate |
|------|------|-----------|
| `exact` | rise_time | ~1/6 |
| `floor` | truncate microseconds | ~0/6 |
| `ceil` | next second if fractional | ~4/6 (fails when rise lands exactly on a second) |
| `nearest` | round to nearest | ~1/6 |
| `plus1` | rise + 1 s | ~5/6 |
| `floor1` | floor(rise) + 1 s | ~5/6 |

`floor1` was selected because it correctly handles both the fractional-rise case (== ceil) and the exact-boundary case (rise + 1). Residual ~1/6 failures are fast-moving azimuth near culmination; the solver retries the connection on rejection.

### 3.4 Generating the 60 pairs

```python
start = rise.utc_datetime().replace(microsecond=0) + timedelta(seconds=1)
diff = sat - station
pairs = []
for k in range(60):
    t = ts.from_datetime(start + timedelta(seconds=k))
    alt, az, _ = diff.at(t).altaz()
    pairs.append(f"{alt.degrees:.4f}:{az.degrees % 360.0:.4f}")
answer = " ".join(pairs)
```

- Altitude and azimuth in degrees, 4 decimal places.
- Azimuth normalized modulo 360.
- Joined with spaces, sent as one line ending in `\n`.

### 3.5 Multi-round loop and retry

- Read until `Where will it be next?>`, parse, compute, submit.
- `Correct!` → next challenge on the same connection.
- `Incorrect!` / deviation → close, reconnect (new random instance), retry.
- Flag appears as `HTB{...}` in the server response; extract and exit.

---

## 4. Solver

Full solver: `/home/scop/.hermes/cache/scratch/htb-antenna/full_solver.py`

Key structure:
- `parse_challenge(text)` :  regex extraction of TLE + station.
- `compute_pointing(tle1, tle2, lat, lon)` :  Skyfield prediction + 60-pair emission.
- `run_once()` :  one persistent connection, loops rounds until flag or rejection.
- `main()` :  retries `run_once()` up to 25 times.

Run:

```bash
python3 full_solver.py
```

---

## 5. Verification

First solver run:

```
=== attempt 1 ===
  round 1: accepted
  round 2: accepted

*** FLAG: HTB{k33p_p01nt1ng_th47_ant3nn4!} ***
```

Both rounds accepted on the first connection; flag returned by the TCP service.

---

## 6. Lessons learned

- **Threshold semantics matter:** "above 30°" means strictly greater than; the first whole-second sample must be `floor(rise) + 1 s`, not the rise instant itself.
- **Empirical validation beats theory:** Analytic rounding modes (exact/nearest/ceil) each failed on boundary cases; only live testing against the service revealed the correct rule.
- **Randomized instances require retry:** Each connection is a new random TLE/station; a robust solver must reconnect and retry on any rejection.
- **Flag source:** The flag is delivered over TCP, not the web page :  consistent with other HTB satellite challenges.

---

## 7. References

- HTB challenge: https://app.hackthebox.com/challenges/Antenna%2520Pointing
- Skyfield: https://rhodesmill.org/skyfield/
- TLE format: Celestrak / NORAD Two-Line Element Set specification
- Companion docs: RUNBOOK.md, EXECUTIVE_REPORT.md, POC.md
