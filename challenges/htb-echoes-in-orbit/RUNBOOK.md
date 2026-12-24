# Echoes in Orbit :  RUNBOOK
**Challenge:** Echoes in Orbit (HTB Satellite Exploitation Track)  
**Difficulty:** Easy | **Category:** Space Systems / Protocol Exploitation  
**Target:** `154.57.164.73:37546` (per-instance; rotates)  
**Flag:** `HTB{2fda463da7b49ea41e7a1bd736747150}`  
**Status:** SOLVED

---

## 1. Objective

Recover the flag from a simulated spacecraft onboard service. The service speaks **CCSDS** over TCP:

- Ground sends **AD-type telecommand (TC) frames** with CRC.
- Spacecraft replies with **CCSDS telemetry (TM) frames**.
- A stateful application command counter must be synchronized (`0x00:BEGIN`) before `GETFLAG` can be issued with the correct expected counter.

---

## 2. Prerequisites

- Python 3 with `struct`, `re`, `socket` (stdlib only :  no pwntools required).
- Network reachability to the challenge host/port.
- The three identifiers confirmed from the server banner: `SCID=12`, `VCID=4`, `APID=83`.

---

## 3. Protocol Stack (outer → inner)

```
TCP socket
└── AD-type Telecommand Frame
    ├── word0: SCID (10 bits) packed into 2 bytes (big-endian)
    ├── word1: VCID (6 bits) + frame-length (10 bits) packed into 2 bytes
    ├── VCFC: Virtual Channel Frame Count (1 byte)
    ├── CCSDS Space Packet
    │   ├── Primary header (6 bytes):
    │   │   word0: version(3)=0, type(1)=TC, secHdr(1)=0, APID(11)=83
    │   │   word1: seq_flags(2)=3(unsegmented), seq_count(14)
    │   │   word2: packet data length = len(payload) - 1
    │   └── Application payload (ASCII text)
    └── CRC-16/CCITT-FALSE (2 bytes, big-endian), poly=0x1021, init=0xFFFF
```

---

## 4. The Three Counters (the core trap)

| Counter | Layer | BEGIN | After ACK | GETFLAG | Purpose |
|---|---|---|---|---|---|
| Application counter | Payload text | `0x00` | `0x01` (ACK consumes it) | `0x02` | App-level command state |
| SpacePacket sequence count | CCSDS header | `0` | | `1` | Packet ordering |
| VCFC | TC frame header | `0` | | `1` | Frame ordering |

**Trap:** After the spacecraft replies `0x01:ACK`, the *next* expected application counter is `0x02`, not `0x01`. Sending `0x01:GETFLAG` yields `APPLICATION: invalid payload or sequence state.`

Payload format is the ASCII string `0xNN:CMD` (e.g. `0x00:BEGIN`, `0x02:GETFLAG`) :  **not** a raw `\x00` byte.

---

## 5. Solver Flow

```
1. Connect to TCP host:port.
2. Read banner until "Awaiting telecommand frame..." appears.
   (The server sometimes sends banner+prompt together; sometimes only the
   banner :  send an empty line first if needed to elicit the prompt.)
3. Send TC frame #1:
   VCFC=0, SP seq=0, payload="0x00:BEGIN"
4. Receive telemetry; regex `0x([0-9a-fA-F]{1,2}):ACK` → counter=1.
5. Send TC frame #2:
   VCFC=1, SP seq=1, payload="0x02:GETFLAG"
6. Receive telemetry; regex `HTB\{[^}\r\n]*\}` → flag.
```

If the server returns `MODEM: No valid TC frame found, CRC check failed.` :  the CRC or outer frame is wrong.  
If it returns `Expected TC frame with VCFC 1 but got 0` :  VCFC is wrong.  
If it returns `Expected SpacePacket with sequence count 1 but got 0` :  seq count is wrong.  
If it returns `APPLICATION: invalid payload or sequence state.` :  transport is fine; payload counter is wrong.

---

## 6. Solver Script

`final.py` (in this challenge's scratch dir) implements the full flow with retry logic:

```bash
python3 final.py
```

Expected output:
```
[attempt 1] HTB{2fda463da7b49ea41e7a1bd736747150}
RESULT: HTB{2fda463da7b49ea41e7a1bd736747150}
```

---

## 7. Verification Evidence

- Frame bytes match the public writeup's known-good frames exactly:
  - BEGIN: `000c1016001053c0000009307830303a424547494ea471`
  - GETFLAG: `000c1018011053c001000b307830323a474554464c4147ac22`
- Live server returned telemetry containing `0x01:ACK` after BEGIN, then `HTB{2fda463da7b49ea41e7a1bd736747150}` after GETFLAG.

---

## 8. Known Quirks

- The challenge host/port rotates per instance. Update `HOST`/`PORT` at the top of the solver.
- The server is single-threaded and rate-limits rapid reconnects. Space solver attempts ~7s apart.
- The initial handshake is inconsistent: sometimes banner+prompt arrive together, sometimes only the banner. The solver handles both by sending `\n` to elicit the prompt, or by sending the BEGIN frame as the first message.
