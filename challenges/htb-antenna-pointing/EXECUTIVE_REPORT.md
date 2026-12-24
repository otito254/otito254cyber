# Antenna Pointing :  Executive Report

**Challenge:** Antenna Pointing (Satellite)
**Platform:** Hack The Box
**Difficulty:** Easy (4.3 / 10) · 260 XP
**Target:** `154.57.164.73:42234` (TCP)
**Flag:** `HTB{k33p_p01nt1ng_th47_ant3nn4!}`
**Assessment date:** 2026-12-20
**Status:** SOLVED

---

## 1. Summary

The "Antenna Pointing" challenge simulates a ground station whose automatic satellite tracking is offline. Operators must manually compute where a satellite will appear in the sky over the first minute of its next visibility window and feed azimuth–elevation pointing data to the antenna tracker. Successful completion returns the challenge flag.

**Outcome:** The challenge was solved programmatically. A Python solver using the Skyfield orbital mechanics library parsed TLE data and ground-station coordinates delivered over TCP, predicted the next satellite pass above 30° elevation, and emitted 60 one-second `altitude:azimuth` samples. All rounds cleared and the flag `HTB{k33p_p01nt1ng_th47_ant3nn4!}` was obtained.

---

## 2. Challenge mechanics

| Element | Description |
|---------|-------------|
| Protocol | Raw TCP, challenge/response per round |
| Input per round | Satellite TLE (2 lines) + ground station `(Lat, Long)` |
| Required output | 60 space-separated `alt:az` pairs, 4 decimal places, one per second |
| Visibility rule | Satellite above 30° elevation above the horizon |
| Timing | First minute of the next contact window |
| Flag delivery | Returned by the TCP service after all rounds clear |

Each TCP connection generates a fresh random satellite TLE and station location. Rounds must be solved sequentially on the same connection; a rejected round forces a reconnect and a new random instance.

---

## 3. Methodology

1. **Reconnaissance:** Connected to `154.57.164.73:42234` to capture the banner and challenge format. Confirmed the service expects `altitude:azimuth` pairs for 60 seconds starting at the next contact window.
2. **Orbital prediction:** Used Skyfield's `EarthSatellite` and `wgs84` to model the satellite and ground station. Skyfield's `find_events()` located the precise moment the satellite rises above 30° elevation.
3. **Sampling rule:** The checker samples at whole-second boundaries strictly above the 30° threshold. The first valid sample is `floor(rise_time) + 1 second` (the banner's example starts at `30.0228°`, never `30.0000°`). This was validated empirically across multiple connections.
4. **Output generation:** For each second `k = 0 … 59`, computed topocentric altitude and azimuth via `(sat − station).at(t).altaz()`, formatted to 4 decimals, azimuth normalized to `[0, 360)`.
5. **Submission:** Sent the 60-pair string as a single line. Repeated for each round until the service returned the flag.
6. **Retry logic:** On any rejection (`Incorrect!` / deviation), the solver reconnects to receive a new random instance and retries, up to 25 attempts.

---

## 4. Results

| Round | Result |
|-------|--------|
| Round 1 | Accepted |
| Round 2 | Accepted |
| Flag | Returned: `HTB{k33p_p01nt1ng_th47_ant3nn4!}` |

The solver completed on its first connection attempt; both rounds were accepted without rejection.

---

## 5. Business impact & relevance

While framed as a satellite tracking exercise, the challenge exercises real-world defensive competencies:

- **Orbital situational awareness:** Predicting satellite passes is foundational to ground-station operations, collision avoidance, and communication scheduling.
- **Precision timing:** Off-by-one-second errors cause tracker mislock :  directly analogous to time-synchronization requirements in SCADA, ICS, and telemetry systems.
- **Data parsing under constraint:** Extracting structured TLE and coordinate data from unstructured service output mirrors log/telemetry parsing in SOC and incident-response workflows.
- **Automation vs. manual operation:** The scenario highlights the risk of relying on manual tracking when automated systems fail :  an availability and resilience concern for space-ground infrastructure.

---

## 6. Recommendations

- Restore and harden the automatic tracking system; manual pointing is error-prone and not sustainable at scale.
- Validate tracker input against ephemeris predictions at sub-second precision to prevent mislock during high-velocity passes.
- Implement input validation and bounds checking on antenna azimuth/elevation commands to prevent out-of-range pointing.
- Log all pointing commands and deviations for forensic review after tracking anomalies.

---

## 7. Conclusion

The Antenna Pointing challenge was solved by combining TLE parsing, Skyfield-based orbital prediction, and precise whole-second sampling anchored to the first instant strictly above the 30° visibility threshold. The flag `HTB{k33p_p01nt1ng_th47_ant3nn4!}` was retrieved from the TCP service after clearing all rounds.

**Supporting documentation:**
- RUNBOOK.md :  operational procedure
- WRITEUP.md :  technical deep-dive
- POC.md :  working solver code
