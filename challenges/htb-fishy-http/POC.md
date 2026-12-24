# POC :  HTB Fishy HTTP

**Challenge:** Fishy HTTP (Easy, 4.5, 260 XP)  
**Flag:** `HTB{Th4ts_d07n37_h77P_s73417hy_revSHELL}`  
**Status:** SOLVED

---

## Proof of Concept

This POC demonstrates the full decode pipeline:

1. Extract POST bodies from `sustraffic.pcapng`
2. Decode server commands from HTML `tagHex` encoding
3. Decode client responses from base64 + dictionary interleaving
4. Recover both flag parts

---

## Files

| File | Purpose |
|------|---------|
| `sustraffic.pcapng` | Network traffic capture |
| `smphost.exe` | Suspicious C2 client binary |
| `decode_all_full.py` | Full decode pipeline (this POC) |
| `decode_commands.py` | Server command decoder |
| `decode_full.py` | Client response decoder |

---

## Running the POC

```bash
cd /home/scop/.hermes/cache/scratch/htb-fishy-http

# Decode server commands from HTML responses
/usr/bin/python3 decode_commands.py

# Decode client POST bodies and recover flag
/usr/bin/python3 decode_all_full.py
```

---

## Decoder: `decode_all_full.py`

```python
import re, urllib.parse, base64

def get_feedback(port):
    """Extract feedback parameter from a client→server POST stream."""
    fn = f'streams/10.142.0.4:{port}->10.142.0.3:80.bin'
    data = open(fn, 'rb').read().decode('latin1', errors='replace')
    m = re.search(r'feedback=([^&\r\n]*)', data)
    return urllib.parse.unquote_plus(m.group(1)) if m else ''

def reconstruct_b64(feedback):
    """Reconstruct base64 string by taking first char of each token."""
    tokens = feedback.split()
    b64_alphabet = set('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=')
    b64_chars = [tok[0] for tok in tokens if tok and tok[0] in b64_alphabet]
    return ''.join(b64_chars)

for port in [49853, 49855, 49857, 49859]:
    fb = get_feedback(port)
    b64 = reconstruct_b64(fb)
    padded = b64 + '=' * ((4 - len(b64) % 4) % 4)
    decoded = base64.b64decode(padded).decode('utf-8', errors='replace')
    print(f'=== Port {port} ===')
    print(decoded)
    print()
```

---

## Decoder: `decode_commands.py`

```python
import re

tagHex = {"cite":"0","h1":"1","p":"2","a":"3","img":"4","ul":"5","ol":"6",
          "button":"7","div":"8","span":"9","label":"a","textarea":"b",
          "nav":"c","b":"d","i":"e","blockquote":"f"}

def decode_command(port):
    fn = f'streams/10.142.0.3:80->10.142.0.4:{port}.bin'
    data = open(fn, 'rb').read().decode('latin1', errors='replace')
    body_match = re.search(r'<body>(.*?)</body>', data, re.DOTALL)
    if not body_match:
        return
    body = body_match.group(1)
    tags = re.findall(r'<(\w+)[\s>]', body)
    hex_str = ''.join(tagHex[t] for t in tags if t != 'li' and t in tagHex)
    command = bytes.fromhex(hex_str).decode('ascii')
    print(f'Port {port}: {command}')

for port in [49852, 49854, 49856, 49858]:
    decode_command(port)
```

---

## Verification

The decoder was verified by re-encoding decoded output and confirming an exact match with the reconstructed base64:

```
Port 49853: Reconstructed b64 length: 40, Re-encoded length: 40, Match: True
Port 49857: Reconstructed b64 length: 484, Re-encoded length: 484, Match: True
```

---

## Flag Recovery

| Port | Source | Fragment |
|------|--------|----------|
| 49856 | Server command: `type HTB{Th4ts_d07n37_` | `Th4ts_d07n37_` |
| 49857 | Client output: `echo 'h77P_s73417hy_revSHELL}'` | `h77P_s73417hy_revSHELL` |

**Flag: `HTB{Th4ts_d07n37_h77P_s73417hy_revSHELL}`**
