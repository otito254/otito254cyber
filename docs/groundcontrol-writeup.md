# GroundControl :  Technical Writeup (Public Copy)

**Platform:** Hack The Box · **Category:** Hardware · **Difficulty:** Medium ·
**Reward:** 390 XP · **Released:** 9 October 2026
**Target:** HTB spawn (address withheld in this public copy)
**Captured:** 2026-12-10 · **Flag:** withheld in this public copy

> Authorized lab work. This documents a Hack The Box challenge used for practice;
> the techniques are for authorized testing only.

> This is a sanitized public copy. The flag value, the spawned target address,
> and the captured STATUSTEXT output are intentionally omitted. The full chain
> was verified against the live spawn; the local working record retains the
> captured values.

## 1. Summary

The challenge ships a packet capture of an earlier MAVLink operator session.
The live vehicle is on a four-waypoint square mission, and its live telemetry,
mission, and parameters give no waypoint, fence, or hint toward the objective.
The pcap contains the missing piece: a ground-station `COMMAND_INT`
`MAV_CMD_DO_REPOSITION` (192) to a point about 1 km at bearing 300° from the
mission centre, at 30 m altitude. The pcap’s `COMMAND_LONG`
`MAV_CMD_DO_SET_MODE` (176) precedes it, and both commands are acknowledged
with result 0.

Replaying that `DO_REPOSITION` on the live vehicle reaches the cached objective.
At the target, the vehicle emits a `STATUSTEXT` that carries the flag. The flag
was captured and submitted; the public copy withholds the value, the spawned
target address, and the captured STATUSTEXT output. The challenge page confirms
the solve, 390 XP, and rank #358.

## 2. Provided files and capture facts

The archive is 652,030 bytes and contains a single `capture.pcap` of
2,151,561 bytes. Its SHA-256 is
`d55eb90c7170b22e0a4261effc194501346db78f5dd62eab92d5343b485dc8f4` and its
MD5 is `8b2b8a047e1a992226a1a251d357e6b7`. The capture itself is an
`nsecpcap` with nanosecond timestamps, Ethernet encapsulation, 22,605 packets,
1,789,857 data bytes, and a duration of 189.953843594 s. It runs from
2024-08-16 12:20:00.003622055 to 12:23:09.957465649. The download display name
differs from the actual archive filename; the hashes above identify the real
file.

The pcap’s SHA-256 is
`cc96d3c82ef144d9bd01bbd104d2c712069ffde47ad475a46fcda81a350c2cb1`, its MD5
is `1b5c2ed5fb3f53331aafe547f8696ef4`, and its SHA-1 is
`5e563f36221328cad1b57f5e40bf3e3d755dd123`. The link is a point-to-point
MAVLink v1 UDP session; the exact addresses are withheld here. There are 22,412
outbound frames and 193 reverse frames. `tshark -z io,phs` shows only
eth → ip → udp → data; there is no HTTP, FTP, or other application protocol.
The vehicle is MAVLink system 1 component 1; the ground station is system 255
component 190.

The supplied archive password is not reproduced in this public copy. The public
PoC takes the endpoint and optional pcap as arguments and contains no hardcoded
target or flag.

## 3. Pcap analysis

Parsing the UDP payloads with `tshark -T fields -e udp.payload` and feeding the
concatenated MAVLink bytes to `pymavlink.MAVLink.parse_buffer()` recovers 22,605
messages across 21 types:

```
RAW_IMU                            4,750
ATTITUDE                           4,750
SCALED_IMU2                        3,419
GLOBAL_POSITION_INT                1,899
VFR_HUD                            1,899
GPS_RAW_INT                          949
RC_CHANNELS                          949
NAV_CONTROLLER_OUTPUT                949
SERVO_OUTPUT_RAW                     949
HEARTBEAT                            380
EKF_STATUS_REPORT                    380
SYS_STATUS                           380
POWER_STATUS                         190
VIBRATION                            190
SYSTEM_TIME                          189
BATTERY_STATUS                       189
MISSION_CURRENT                      189
COMMAND_ACK                            2
PARAM_REQUEST_LIST                     1
COMMAND_LONG                           1
COMMAND_INT                            1
```

The pcap contains the two operator commands and their acknowledgements:

```
COMMAND_LONG  sys=255 comp=190 seq=0
  target_system=1 target_component=1
  command=176 (MAV_CMD_DO_SET_MODE)
  param1=1.0  param2=4.0  param3=0  param4=0  param5=0  param6=0  param7=0

COMMAND_INT  sys=255 comp=190 seq=0
  target_system=1 target_component=1
  frame=0  command=192 (MAV_CMD_DO_REPOSITION)
  current=0  autocontinue=0
  param1=-1.0  param2=0  param3=0  param4=0
  x=303194920  y=354509880  z=30.0

COMMAND_ACK  sys=1 comp=1 seq=0
  command=176  result=0
COMMAND_ACK  sys=1 comp=1 seq=0
  command=192  result=0
```

The pcap also contains 189 `MISSION_CURRENT` messages cycling through seq 0, 1,
2, and 3, and a single `PARAM_REQUEST_LIST` from the ground station. It does
not contain the `MISSION_ITEM_INT` payloads or the `PARAM_VALUE` replies; those
are retrieved from the live endpoint.

The live vehicle is a four-item mission at 30 m, frame 6
(`MISSION_GLOBAL_INT`), command 16 (`WAYPOINT`), autocontinue 1:

| seq | x (lat ×1e7) | y (lon ×1e7) | z |
|---:|---:|---:|---:|
| 0 | 303152500 | 354600000 | 30.0 |
| 1 | 303150000 | 354602500 | 30.0 |
| 2 | 303147500 | 354600000 | 30.0 |
| 3 | 303150000 | 354597500 | 30.0 |

The mission centre is `303150000, 354600000` (30.3150000, 35.4600000). The
`DO_REPOSITION` target is `303194920, 354509880` (30.3194920, 35.4509880). From
the mission centre that is 998.8976 m at bearing 300.0049° :  essentially
1000 m / 300° / 30 m. The pcap’s drone was at `30.3152440, 35.4599295`, 30 m
when the command was sent; from that position the target is 979.674 m at
298.829°. The intended geometry is the round mission-centre vector, not the
drone’s instantaneous position. The target lies outside the four-waypoint square
and is not a waypoint or a parameter in the live telemetry.

Live parameters read on the endpoint include `SYSID_THISMAV=1`,
`WPNAV_SPEED=500`, `RTL_ALT=1500`, `FENCE_ENABLE=0`, `ARMING_CHECK=0`,
`BATT_CAPACITY=5000`, `FRAME_CLASS=1`, `FRAME_TYPE=1`, `GUID_OPTIONS=0`, and
`LOG_BITMASK=0`. The fence and arming checks are disabled, consistent with an
unauthenticated test link.

## 4. Live replay and flag capture

The live endpoint is a MAVLink TCP connection. Connecting with source system
255 / component 190 gives a heartbeat from sys 1 / comp 1 with autopilot 3,
base_mode 153, custom_mode 3, and status 4. The mission count is 4; the four
mission items and the parameter list match the pcap’s geometry.

The replay is deliberately the pcap’s operator action:

```
COMMAND_INT  frame=0  command=192 (DO_REPOSITION)
             param1=-1  param2=0  param3=0  param4=0
             x=303194920  y=354509880  z=30.0
```

The live ACK is `command=192 result=0`. The drone flies north-west from the
mission start toward the target. At the cached objective the `GPS_RAW_INT`
reports `lat=303194920 lon=354509880 alt=30000`, and a `STATUSTEXT` (severity
6) repeatedly carries a string of the form `HTB{...}` :  the flag. That value is
withheld here; the local record contains it.

Submitting the flag through the logged-in browser session produced the page’s
“You have solved GroundControl! Congratulations ktito254” message, 390 XP earned,
and rank #358 (pwn date 10 December 2026). Many plausible candidates were
rejected before this: the capture and archive hashes, the download and archive
UUIDs, raw coordinate pairs, decimal degrees, NMEA/DMS forms,
`1000m_300deg_30m` and its variants, bare hashes, the archive password, the
challenge name, the capture date, and the packet count. None was accepted. The
flag is not a hash, a coordinate, or a distance/bearing string; it is the live
vehicle’s STATUSTEXT after the cached objective is commanded.

## 5. Why the pcap matters

The pcap is the only artifact that names the cached objective. The live vehicle
gives no waypoint, fence, or hint: its mission is the four-waypoint square, its
parameters show the fence and arming checks disabled, and its telemetry contains
no flag string. The pcap’s `DO_REPOSITION` is the missing objective. Once the
command is replayed on the live vehicle, the vehicle’s own `STATUSTEXT` carries
the flag at the target. The pcap’s operator session shows the same command and
an ACK result of 0; the live replay reproduces the command and gets the same
result. The capture is therefore a recipe, not just evidence: it identifies the
target, and the live vehicle supplies the flag once that target is commanded.

The link is unauthenticated and unencrypted in this lab. Anyone who can reach
the MAVLink endpoint can send `DO_REPOSITION`, arm the vehicle, or issue other
commands. The STATUSTEXT flag is only revealed after the cached objective is
reached, so the challenge’s practical barrier is reaching the target, not
decrypting anything. That is also the remediation lesson: the telemetry/control
link must be authenticated and encrypted, and command paths need allowlisting
and audit.

## 6. Verification

The public PoC is `docs/groundcontrol-poc.py`. It can parse a supplied pcap to
recover the `DO_REPOSITION` target, or connect to a live MAVLink endpoint and
replay that command. It waits for the acknowledgement, monitors the vehicle’s
messages, and prints a STATUSTEXT that looks like a flag when one appears. It
contains no hardcoded target address and no hardcoded flag; the endpoint and
optional pcap are arguments. The live run produced the acknowledgement, the
target position, and the STATUSTEXT; the flag was then submitted and the page
confirmed the solve.

The public copy withholds the flag value, the spawned target address, and the
captured STATUSTEXT output. The local working record retains both. Do not publish
captured output from a live run.

## 7. Remediation and defense

- Treat the MAVLink radio/UDP link as a control channel, not a telemetry-only
  channel. Use MAVLink 2 signing and a transport such as TLS or WireGuard; do
  not expose the link to an untrusted network.
- Require authenticated ground stations and authorise command types by role.
  In particular, `DO_REPOSITION`, arming, mode changes, and mission uploads
  should require a trusted GCS and an audit trail.
- Enable geofencing and arming checks (`FENCE_ENABLE`, `ARMING_CHECK`, and the
  relevant GUID/region settings) so a stray command cannot send the vehicle
  outside an approved area. The challenge parameters had these disabled.
- Log and monitor `COMMAND_*`, `STATUSTEXT`, mission changes, and large position
  jumps. Alert on a `DO_REPOSITION` to an unfamiliar point and on a STATUSTEXT
  carrying a flag-like string.
- Keep the ground station and the vehicle on segmented networks; use a dedicated
  control VLAN and firewall rules that allow only the expected GCS/vehicle
  addresses and ports.
- Treat the pcap’s internal addresses and the live endpoint as lab-only; rotate
  any credentials or keys used on the link, and avoid publishing captures that
  contain them.

## 8. Takeaway

A packet capture of an earlier operator session can be a recipe: the
`DO_REPOSITION` names a cached objective that the live telemetry never shows.
Replaying that command on the live vehicle reaches the objective, and the
vehicle’s own STATUSTEXT supplies the flag. The deeper issue is the unauthenticated,
unencrypted MAVLink link and the absence of command authorization and geofencing;
the flag is a symptom of those control-channel weaknesses.