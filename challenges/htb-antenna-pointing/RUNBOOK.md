# Antenna Pointing :  HTB Challenge Runbook

**Challenge:** Antenna Pointing (Satellite)
**Category:** Orbital Mechanics / Satellite Tracking
**Difficulty:** Easy (4.3 / 10) · 260 XP
**Target:** `154.57.164.73:42234` (TCP)
**Flag:** `HTB{k33p_p01nt1ng_th47_ant3nn4!}`
**Status:** SOLVED
**Solver:** `/home/scop/.hermes/cache/scratch/htb-antenna/full_solver.py`

---

## 1. Objective

The ground station's automatic tracking system is offline. The service provides a satellite TLE (Two-Line Element set) and a ground control station's `(Lat, Long)`. For each round, return 60 space-separated `altitude:azimuth` pairs (4 decimal places) :  one pair per second for the first minute of the next contact window, where the satellite is above 30° elevation. After all rounds clear, the TCP service returns the flag.

---

## 2. Prerequisites

| Item | Detail |
|------|--------|
| Host OS | Parrot Security OS 7.4 |
| Python | 3.13 |
| Python package | `skyfield` (`pip install skyfield --break-system-packages`) |
| Network | Outbound TCP to `154.57.164.73:42234` |
| Solver script | `full_solver.py` (see POC.md) |

Install the dependency once:

```bash
pip install skyfield --break-system-packages
```

---

## 3. Procedure

### Step 1 :  Connect to the service

Open a raw TCP connection to the challenge endpoint. The service sends a welcome banner, then per-round challenge text ending with the prompt `Where will it be next?>`.

```bash
# Manual inspection (optional)
nc 154.57.164.73 42234
```

### Step 2 :  Parse the challenge payload

Each round contains:

```
Challenge Sat N
TLE:
DIGITWIN HTB
1 01337U 00000A   26354.79871296+.00000000  00000-0  14605-4 0 321  2
2 01337  51.0393  70.4318 0048857 215.8604 259.9569 14.91724054493613
Station location:
(Lat,Long): 44.9154285423022,-167.0420330222625

Where will it be next?>
```

Extract with regex:
- TLE line 1: `^1 \d{5}U .+`
- TLE line 2: `^2 \d{5} .+`
- Station: `\(Lat,Long\):\s*([-\d.]+),\s*([-\d.]+)`

### Step 3 :  Compute the next contact window

Using Skyfield:

1. Build `EarthSatellite` from the two TLE lines and `wgs84.latlon(lat, lon)` for the station.
2. Define the search window: `ts.now()` to `now + 24 hours`.
3. Call `sat.find_events(station, now, end, altitude_degrees=30.0)`.
4. Event codes: `0 = rise`, `1 = culminate`, `2 = set`.
5. Take the first **rise** event :  that is the start of the next contact window.

### Step 4 :  Determine the sample start time (critical detail)

The checker samples at **whole-second boundaries strictly above 30° elevation**. The example in the banner starts at `30.0228:…`, never `30.0000`. Therefore:

> **start = floor(rise_time) + 1 second**

Truncate the rise datetime to whole seconds, then add one second. This is the first whole second at which elevation is strictly above the 30° threshold.

Iterative testing confirmed this rule:
- `exact` rise time → rejected (elevation ≈ 30.0000, not "above").
- `nearest` / `ceil` → rejected on boundary cases.
- `floor + 1s` → accepted (5/6 connections; residual failures are fast-moving azimuth near culmination, mitigated by connection retry).

### Step 5 :  Emit 60 alt:az pairs

For `k = 0 … 59`:

```python
t = ts.from_datetime(start + timedelta(seconds=k))
alt, az, _ = (sat - station).at(t).altaz()
pair = f"{alt.degrees:.4f}:{az.degrees % 360.0:.4f}
```

Join all 60 pairs with spaces and send as a single line terminated by `\n`.

### Step 6 :  Handle multi-round loop

- After a correct submission, the service replies `Correct!` and sends the next challenge on the **same connection**.
- Repeat parse → compute → submit for each round until the service returns `HTB{...}`.
- If any round returns `Deviation found: … Incorrect!`, close and reconnect (new random TLE/station), then retry.

### Step 7 :  Capture the flag

The flag is delivered by the TCP service after the final round, not on the web page:

```
*** FLAG: HTB{k33p_p01nt1ng_th47_ant3nn4!} ***
```

---

## 4. Solver execution

```bash
cd /home/scop/.hermes/cache/scratch/htb-antenna
python3 full_solver.py
```

Expected output (stderr shows round progress; stdout is the flag):

```
=== attempt 1 ===
  round 1: accepted
  round 2: accepted

*** FLAG: HTB{k33p_p01nt1ng_th47_ant3nn4!} ***
```

The solver retries the whole connection up to 25 times if a round is rejected.

---

## 5. Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| `Deviation found: alt: -0.5…, az: 0.5…` | Sample start too early/late (~1 s off) | Use `floor(rise) + 1 s`; retry connection |
| `Could not parse challenge` | TLE/station regex mismatch | Verify challenge text contains both TLE lines and `(Lat,Long):` |
| No rise in 24 h | Satellite not passing over station | Reconnect (generates a new random satellite) |
| `skyfield` import error | Package not installed | `pip install skyfield --break-system-packages` |

---

## 6. Cleanup

No persistent changes to the target. The solver opens and closes TCP connections; no artifacts are left on the service. Local files:

- Solver: `/home/scop/.hermes/cache/scratch/htb-antenna/full_solver.py`
- Harness (mode testing): `/home/scop/.hermes/cache/scratch/htb-antenna/harness.py`

---

## 7. References

- HTB challenge page: https://app.hackthebox.com/challenges/Antenna%2520Pointing
- Skyfield documentation: https://rhodesmill.org/skyfield/
- TLE format reference: `satellite-visibility-ctf` skill (Hermes profile)
