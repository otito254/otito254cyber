# Executive Report: HTB First Contact Challenge Resolution

## Summary
Successfully solved the **First Contact** orbital mechanics challenge on Hack The Box (Hack The Orbit track), obtaining the flag `HTB{s4tell1735_4r3_4_d15h_b357_53rv3d_c0ld!}`.

## Challenge Context
- **Track**: Satellite Exploitation (9-challenge series)
- **Position**: Challenge 1 of 9 :  "Welcome to orbital mechanics"
- **Category**: Misc / Orbital Mechanics
- **Difficulty**: Very Easy
- **Target Service**: TCP-based "HTB Space Center" at `154.57.164.83:34419`

## Problem Statement
A ground station's automated pass prediction system was offline. Given:
- Satellite Two-Line Element sets (TLEs) :  mean orbital elements for SGP4 propagator
- Ground station coordinates (latitude/longitude)
- Requirement: Compute all visibility windows in the next 24 hours where satellite elevation ≥ 30°

## Solution Approach
Developed an automated Python solver using the **Skyfield astronomy library** (SGP4 propagator):

1. **Persistent TCP Session** :  Single connection handles all 3 rounds
2. **Dynamic Parsing** :  Regex extraction of TLEs and coordinates per round
3. **Orbital Propagation** :  Skyfield's `EarthSatellite.find_events()` with 30° elevation mask
4. **Event Filtering** :  Rise (0) / Culminate (1) / Set (2) events; skip current window
5. **Timestamp Formatting** :  UTC ISO-8601 with 'Z' suffix, space-separated

## Technical Highlights
| Aspect | Implementation |
|--------|----------------|
| Propagator | SGP4 via Skyfield (industry standard) |
| Time System | UTC, Skyfield built-in timescale |
| Coordinate Frame | WGS84 ellipsoid via `wgs84.latlon()` |
| Elevation Mask | 30° minimum (challenge requirement) |
| Prediction Horizon | 24 hours from connection time |
| Output Format | `YYYY-MM-DDTHH:MM:SSZ` (space-separated) |

## Execution Results
```
Round 1 (Sat 1): 2 visibility windows → Correct!
Round 2 (Sat 2): 3 visibility windows → Correct!
Round 3 (Sat 3): 3 visibility windows → Correct!
Round 4: Flag returned → HTB{s4tell1735_4r3_4_d15h_b357_53rv3d_c0ld!}
```

## Key Learnings
1. **SGP4 is mandatory** :  Kepler solvers introduce km-level errors for TLEs
2. **Stateful protocol** :  All 3 rounds in one TCP session; new TLEs per round
3. **Edge cases exist** :  Some satellite/station pairs yield 0 windows (valid)
4. **Fixed-column parsing** :  TLE format is position-sensitive; never edit manually
5. **Skyfield `find_events()`** :  Superior to manual binary search for rise/set detection

## Operational Impact
- Demonstrates capability to perform orbital pass prediction from raw TLEs
- Validates use of industry-standard SGP4 propagation for ground station operations
- Establishes foundation for subsequent satellite track challenges (CCSDS packets, RF links, etc.)

## Artifacts
- Solver: `solve_find_events.py` (reusable for similar challenges)
- Runtime: ~5 seconds end-to-end
- Dependencies: `skyfield` (includes `sgp4`, `jplephem`, `numpy`)

## Recommendation
Proceed to **Baby Frame** (Challenge 2) :  CCSDS space packet construction and spacecraft communication.
