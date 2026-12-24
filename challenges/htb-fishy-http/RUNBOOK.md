# RUNBOOK :  HTB Fishy HTTP

**Challenge:** Fishy HTTP (Easy, 4.5, 260 XP)  
**Files:** `sustraffic.pcapng`, `smphost.exe`  
**Flag:** `HTB{Th4ts_d07n37_h77P_s73417hy_revSHELL}`  
**Status:** SOLVED

---

## Overview

A suspicious program (`smphost.exe`) makes HTTP requests to a web server. Reviewing the traffic capture (`sustraffic.pcapng`) and the executable reveals a command-and-control channel:

- **Server → Client:** HTML responses encode shell commands via `tagHex` (HTML tag → hex digit mapping).
- **Client → Server:** Command output is base64-encoded and obfuscated by interleaving random dictionary words between each base64 character (`EncodeData`).

The flag is split into two parts:
- **Part 1:** Embedded in the server's command filename (`Th4ts_d07n37_`)
- **Part 2:** Returned as command output (`h77P_s73417hy_revSHELL`)

---

## Prerequisites

- `scapy` (available via `/usr/bin/python3`) for pcap parsing
- Python 3 standard library (`re`, `urllib.parse`, `base64`)
- `ilspycmd` + .NET SDK for decompilation (optional; binary is ReadyToRun native x64)

---

## Step 1 :  Extract POST Bodies from the PCAP

The pcap contains 18 TCP streams between client `10.142.0.4` and server `10.142.0.3:80`. Four POST requests on ports `49853`, `49855`, `49857`, `49859` carry feedback data:

```
POST /submit_feedback
name=Test+User&feedback=<encoded-output>
```

Extract each POST body with scapy TCP stream reassembly:

```python
from scapy.all import rdpcap
pkts = rdpcap('sustraffic.pcapng')
# Reassemble TCP streams by (src, sport, dst, dport) tuple
# Filter client→server POST streams on ports 49853/49855/49857/49859
# Extract feedback parameter via urllib.parse.unquote_plus
```

---

## Step 2 :  Decode the Server Commands (`DecodeData`)

### Encoding algorithm

`tagHex` maps HTML tags to hex digits:

| Tag | Hex | Tag | Hex |
|-----|-----|-----|-----|
| cite | 0 | label | a |
| h1 | 1 | textarea | b |
| p | 2 | nav | c |
| a | 3 | b | d |
| img | 4 | i | e |
| ul | 5 | blockquote | f |
| ol | 6 | | |
| button | 7 | | |
| div | 8 | | |
| span | 9 | | |

Client extracts all non-`<li>` tags from `<body>`, concatenates their hex values, then hex→ASCII to recover the command.

### Decoding

```python
import re

tagHex = {"cite":"0","h1":"1","p":"2","a":"3","img":"4","ul":"5","ol":"6",
          "button":"7","div":"8","span":"9","label":"a","textarea":"b",
          "nav":"c","b":"d","i":"e","blockquote":"f"}

body = "<html body content>"
tags = re.findall(r'<(\w+)[\s>]', body)
hex_str = ''.join(tagHex[t] for t in tags if t != 'li' and t in tagHex)
command = bytes.fromhex(hex_str).decode('ascii')
```

**Recovered commands:**

| Port | Command |
|------|---------|
| 49852 | `whoami` |
| 49854 | `systeminfo` |
| 49856 | `dir && cd \Users\pakcyberbot\Documents\ && type HTB{Th4ts_d07n37_` |
| 49858 | `dir && cd \Users\pakcyberbot && echo 'you are hacked' > notes.txt` |

---

## Step 3 :  Decode the Client Responses (`EncodeData`)

### Encoding algorithm

For each base64 character `c` in `base64(command_output)`:

1. If `c.lower()` is a key in `wordsDict`: output `c <random-word-starting-with-same-letter> `
2. Else (digit, `+`, `/`, `=`): output `c `

### Decoding

Take the **first character of every space-separated token** in the `feedback` value to reconstruct the base64 string, then base64-decode:

```python
import base64

fb = "<feedback-value>"
tokens = fb.split()
b64_alphabet = set('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=')
b64_chars = [tok[0] for tok in tokens if tok and tok[0] in b64_alphabet]
b64 = ''.join(b64_chars)
decoded = base64.b64decode(b64 + '=' * ((4 - len(b64) % 4) % 4)).decode()
```

---

## Step 4 :  Recover the Flag

| Port | Decoded content | Flag part |
|------|----------------|-----------|
| 49853 | `windows-instanc\pakcyberbot` | |
| 49855 | systeminfo output | |
| 49857 | `dir C:\Temp` + `echo 'h77P_s73417hy_revSHELL}'` | **Part 2** |
| 49859 | `dir C:\Temp` output | |

**Flag Part 1** (from port 49856 command): `Th4ts_d07n37_`  
**Flag Part 2** (from port 49857 command output): `h77P_s73417hy_revSHELL`

**Full flag: `HTB{Th4ts_d07n37_h77P_s73417hy_revSHELL}`**

---

## Notes

- The binary `smphost.exe` is ReadyToRun native x64 :  managed decompilers (dnSpy, ilspycmd on main assembly) fail; decompilation succeeded by targeting `MyProject.dll` as the single-file bundle entry point.
- Only non-dictionary OOV tokens in feedback bodies: `+`, `=` (base64 padding), rare `Fox`/`Yacht`.
- The `810` digit string seen in some GET responses is a page counter, not flag data.
