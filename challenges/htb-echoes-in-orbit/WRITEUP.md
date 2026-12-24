# Echoes in Orbit :  WRITEUP
**Challenge:** Echoes in Orbit (HTB Satellite Exploitation Track)  
**Target:** `154.57.164.73:37546` | **Difficulty:** Easy | **Status:** SOLVED  
**Flag:** `HTB{2fda463da7b49ea41e7a1bd736747150}`

---

## 1. Challenge Scenario

A secondary onboard service on spacecraft ID 12 runs on APID 83 over virtual channel 4. It implements a stateful command interface for ground testing:

- Accepts CCSDS space packets with payload format `0x00:BEGIN` (counter starts at zero).
- Replies with the incremented counter and an ACK.
- After synchronization, `GETFLAG` can be issued using the expected counter.
- Communication via AD-type telecommand frames with CRC; responses parsed from CCSDS telemetry frames.

A starter `client.py` was provided but only contained function stubs (`generate_space_packet`, `generate_tc_frame`, `main`) with demo values (APID=42, VCID=3) that did not match the challenge.

---

## 2. Reconnaissance

Connecting to the target:

```
$ nc 154.57.164.73 37546
SPACECRAFT LINK ESTABLISHED
SCID=12 VCID=4 APID=83
Awaiting telecommand frame...
```

The server discloses all required identifiers: `SCID=12`, `VCID=4`, `APID=83`.

Sending raw text (`BEGIN`, `GETFLAG`, `\x00:BEGIN`) or malformed binary frames all produced the same `Awaiting telecommand frame...` reprompt, indicating a binary frame parser that rejects invalid input silently.

Sending oversized padding revealed the modem validates complete frames: at 275 bytes it responded `MODEM: No valid TC frame found, CRC check failed.` :  proving it reads a full frame and validates CRC before the application layer sees anything.

---

## 3. Protocol Reverse-Engineering

### 3.1 AD-type Telecommand Frame

From probing and cross-referencing CCSDS AOS/TC frame specs plus the public writeup's known-good frames, the frame accepted by this challenge is:

```
Offset  Field             Size  Meaning
0x00    word0             2B    SCID (10 bits) in top bits, big-endian
0x02    word1             2B    VCID (6 bits) + frame length (10 bits)
0x04    VCFC              1B    Virtual Channel Frame Count
0x05    CCSDS Space Packet  N   inner packet
0x05+N  CRC-16/CCITT-FALSE 2B  poly=0x1021, init=0xFFFF, big-endian
```

word0 = `0x000C` (SCID 12)  
word1 = `(VCID << 10) | (total_len - 1)` → `0x1016` for BEGIN, `0x1018` for GETFLAG  
CRC is plain CRC-16/CCITT-FALSE (xorout=0), not complemented.

Verified byte-for-byte against known-good frames:
- BEGIN: `000c1016001053c0000009307830303a424547494ea471`
- GETFLAG: `000c1018011053c001000b307830323a474554464c4147ac22`

### 3.2 CCSDS Space Packet (primary header only)

```
word0: version(3)=0, type(1)=TC, secHdr(1)=0, APID(11)=83  → 0x1053
word1: seq_flags(2)=3 (unsegmented), seq_count(14)         → 0xC000 (seq 0) / 0xC001 (seq 1)
word2: packet data length = len(payload) - 1               → 0x0009 (BEGIN, 10B) / 0x000B (GETFLAG, 12B)
```

### 3.3 Payload (Application Layer)

ASCII string `0xNN:CMD`, **not** a raw byte counter:

- BEGIN: `0x00:BEGIN` → reply `0x01:ACK`
- GETFLAG: `0x02:GETFLAG` → reply `0x03:HTB{...}`

---

## 4. The Three Counters (Core Trap)

Three independent counters exist at three layers:

| Counter | Layer | BEGIN | GETFLAG |
|---|---|---|---|
| Application counter | Payload string | `0x00` | `0x02` |
| SpacePacket seq count | CCSDS header | `0` | `1` |
| VCFC | TC frame header | `0` | `1` |

The ACK response `0x01:ACK` **consumes** counter `0x01`, so the next expected application counter is `0x02`. Sending `0x01:GETFLAG` produces `APPLICATION: invalid payload or sequence state.` even though transport, CRC, APID, VCFC, and seq count are all correct.

---

## 5. Exploitation Steps

```
Step 1: Connect, read banner until "Awaiting telecommand frame..."
Step 2: Send TC frame #1: VCFC=0, SP seq=0, payload="0x00:BEGIN", CRC-16/CCITT-FALSE
Step 3: Parse telemetry for `0x([0-9a-fA-F]{1,2}):ACK` → counter=1
Step 4: Send TC frame #2: VCFC=1, SP seq=1, payload="0x02:GETFLAG"
Step 5: Parse telemetry for `HTB\{...\}` → flag
```

Server error messages are useful for debugging:
- `CRC check failed` → outer frame/CRC wrong
- `Expected TC frame with VCFC 1 but got 0` → VCFC wrong
- `Expected SpacePacket with sequence count 1 but got 0` → seq count wrong
- `APPLICATION: invalid payload or sequence state.` → payload counter wrong

---

## 6. Solver Code (`final.py`)

The solver uses only the Python standard library (`socket`, `struct`, `re`, `time`). It:

1. Computes CRC-16/CCITT-FALSE over the frame body.
2. Builds the AD-type TC frame wrapping the CCSDS space packet.
3. Handles the inconsistent initial handshake (banner-only vs banner+prompt).
4. Retries the BEGIN frame up to 3 times to absorb server quirks.
5. Extracts the ACK counter, then sends GETFLAG with counter `ack+1`.
6. Extracts and prints the `HTB{...}` flag.

Key builder functions:

```python
def crc16_ccitt_false(data):
    crc = 0xFFFF
    for b in data:
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc & 0xFFFF

def build_space_packet(payload, seq_count):
    first_word  = (0 << 13) | (1 << 12) | (0 << 11) | (APID & 0x07FF)
    second_word = (3 << 14) | (seq_count & 0x3FFF)
    return struct.pack(">HHH", first_word, second_word, len(payload) - 1) + payload

def build_tc_ad_frame(space_packet, vcfc):
    total_len = 5 + len(space_packet) + 2
    word0 = SCID & 0x03FF
    word1 = ((VCID & 0x3F) << 10) | ((total_len - 1) & 0x03FF)
    body  = struct.pack(">HHB", word0, word1, vcfc & 0xFF) + space_packet
    crc   = crc16_ccitt_false(body)
    return body + struct.pack(">H", crc)
```

---

## 7. Execution Output

```
[attempt 1] HTB{2fda463da7b49ea41e7a1bd736747150}
RESULT: HTB{2fda463da7b49ea41e7a1bd736747150}
```

Telemetry received after GETFLAG (hex excerpt):
```
... 30 78 30 32 3a 47 45 54 46 4c 41 47 ... 0x03:HTB{2fda463da7b49ea41e7a1bd736747150} ...
```

---

## 8. Lessons Learned

- Treat protocol challenges as layered state machines: transport (VCFC/CRC), packet (APID/seq), application (payload counter) must each be correct independently.
- Error messages from the server are an oracle :  use them to isolate which layer is wrong.
- The advertised banner values (SCID/VCID/APID) are ground truth; do not trust starter-file demo values.
- Payload counters are textual (`0xNN:`), not raw binary bytes.
- The server is single-threaded and rate-limits rapid reconnects :  space attempts apart.
