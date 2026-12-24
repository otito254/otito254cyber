# Echoes in Orbit :  EXECUTIVE REPORT
**Challenge:** Echoes in Orbit (HTB Satellite Exploitation Track)  
**Target:** `154.57.164.73:37546` | **Difficulty:** Easy | **Status:** SOLVED  
**Flag:** `HTB{2fda463da7b49ea41e7a1bd736747150}`  
**Prepared:** 2026-12-20 | **Classification:** Internal :  Authorized Lab Practice

---

## 1. Executive Summary

A secondary onboard service on spacecraft ID 12 (APID 83, virtual channel 4) was found running a stateful command interface used for ground testing and validation. The service accepts CCSDS space packets over AD-type telecommand frames with CRC, and responds with CCSDS telemetry frames.

The interface was successfully penetrated through a three-step protocol exchange:

1. Synchronize the application command counter with `0x00:BEGIN`.
2. Receive the spacecraft ACK (`0x01:ACK`), which advances the expected counter to `0x02`.
3. Issue `GETFLAG` with counter `0x02` to retrieve the flag.

**Result:** Flag `HTB{2fda463da7b49ea41e7a1bd736747150}` recovered. The vulnerability is not a traditional memory-corruption bug but a **protocol-state design weakness**: the command counter advances independently of the attacker's intent, and the correct `GETFLAG` counter (`0x02`) must be derived from the ACK response rather than assumed (`0x01`).

---

## 2. Business Impact

- **Confidentiality:** Full compromise of the onboard service's flag/secret.
- **Integrity:** An attacker who can inject valid telecommand frames can issue arbitrary commands once synchronized.
- **Availability:** Not directly impacted, but malformed frames are rejected by the modem layer (CRC check).
- **Prerequisite:** Network reachability to the telecommand port; no authentication is required beyond knowing SCID/VCID/APID (which the server advertises in its banner).

---

## 3. Root Cause

The service relies on **obscurity of the protocol layering** rather than access control:

- No authentication or authorization on the telecommand interface.
- SCID/VCID/APID are disclosed in plaintext on connection.
- Application state (command counter) is advanced by the server's own ACK response, creating a desynchronization trap for operators who assume `ACK: 0x01` means "next counter is 0x01."
- CRC protects against accidental corruption, not against a capable sender.

---

## 4. Remediation Recommendations

| Priority | Recommendation |
|---|---|
| High | Add mutual authentication / command signing to the telecommand link so arbitrary ground stations cannot inject frames. |
| High | Bind the application command counter to an explicit session/nonce rather than auto-advancing on every ACK. |
| Medium | Do not advertise SCID/VCID/APID in an unauthenticated banner. |
| Medium | Reject replayed or out-of-sequence VCFC/sequence-count values at the application layer, not just the modem layer. |
| Low | Log and alert on failed CRC / invalid frame attempts for intrusion detection. |

---

## 5. Conclusion

This challenge demonstrates that satellite ground-segment interfaces can be attacked at the **protocol and state-machine layer** without any binary exploitation. Understanding CCSDS framing, the three independent counters, and the state-transition semantics of the ACK response were sufficient to retrieve the flag.
