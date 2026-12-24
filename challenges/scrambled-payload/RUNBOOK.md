# Scrambled Payload :  Operational Runbook

**Challenge:** Scrambled Payload  
**Platform:** Hack The Box (Challenges)  
**Difficulty:** Very Easy  
**Category:** Malware Analysis / VBScript Deobfuscation  
**Flag:** `HTB{ScR4MBL3D_VB_Scr1PT1NG}`  

---

## 1. Objective

Analyze a scrambled VBScript payload (`payload.vbs`, inside a ZIP protected with password `hackthebox`) recovered from a malware campaign. The payload appears to do nothing because it targets a specific device. Deobfuscate the script, reconstruct the validation logic, and determine the target computer name :  which is the flag.

## 2. Prerequisites

- The ZIP file (password: `hackthebox`) containing `payload.vbs`.
- Python 3 for deobfuscation (no execution of the VBScript required).

## 3. Step-by-Step Procedure

### Step 1 :  Extract the payload

```bash
unzip -P hackthebox <challenge.zip> -d extracted/
# extracting: payload.vbs  (60 KB, single line, no line terminators)
```

### Step 2 :  Identify the obfuscation

The VBScript:
1. Builds object names via `Chr((a*b)mod 256)` arithmetic (e.g. `ADODB.Stream`, `MSXML2.DOMDocument`, `WScript.Network`, `RegExp`).
2. Stores a base64 blob in `A.text`, decodes it via MSXML `bin.base64` → `nodeTypedValue`, writes it to an `ADODB.Stream`, then `Execute`s it.
3. The decoded layer contains 9 scramble chunks of the form:
   `d="":for i=0to N:d=d+Chr((Array(...)(i) OP OFF)mod 256):Next:Execute d`
   where OP ∈ {`+`, `*`, `xor`}.

### Step 3 :  Decode the outer base64 blob

```python
import base64, re
code = open('payload.vbs').read()
blob = re.search(r'A\.text\s*=\s*"([A-Za-z0-9+/]{80,}={0,2})"', code).group(1)
layer0 = base64.b64decode(blob).decode()
```

### Step 4 :  Decode each scramble chunk

Each chunk: `Chr((Array(arr)(i) OP OFF)mod 256)` for `i` in `0..N`.  
Decode with cyclic array indexing `arr[i % len(arr)]`:

| Op | Formula |
|----|---------|
| `+` | `chr((arr[i%len] + OFF) % 256)` |
| `*` | `chr((arr[i%len] * OFF) % 256)` |
| `xor` | `chr((arr[i%len] ^ OFF) % 256)` |

Concatenate all 9 decoded chunks in order → the full deobfuscated VBScript.

### Step 5 :  Resolve remaining `Chr()` expressions

Replace `Chr((a*b)mod 256)` and `Chr(N)` with their literal characters to get plain VBScript.

### Step 6 :  Reconstruct the validation logic

The deobfuscated script:
1. `b.WriteText(WScript.Network.ComputerName)` → ADODB.Stream
2. `n.nodeTypedValue = b.Read` via MSXML `base64` element → `n.text` = base64(computer name)
3. Tests `n.text` against 3 `RegExp` patterns; if any fail → `WScript.Quit`
4. If all pass → `MsgBox("Correct!")`

The 3 patterns:
- Pattern 1: `^.{36}$` (base64 must be 36 chars)
- Pattern 2: `^[{Sp][F7H][R1t]...[r39]$` (36 char-class positions)
- Pattern 3: `^[WoS][cFe][_yR]...[of9]$` (36 char-class positions)

### Step 7 :  Solve for the target string

The target `n.text` = base64(computer name) must satisfy all 3 patterns. Intersect the char-class sets at each position:

```
S = SFRCe1NjUjRNQkwzRF9WQl9TY3IxUFQxTkd9
```

### Step 8 :  Decode to recover the flag

```python
import base64
S = "SFRCe1NjUjRNQkwzRF9WQl9TY3IxUFQxTkd9"
print(base64.b64decode(S).decode())
# HTB{ScR4MBL3D_VB_Scr1PT1NG}
```

The target computer name is `HTB{ScR4MBL3D_VB_Scr1PT1NG}` :  this is the flag.

## 4. Key Artifacts

- Payload: `extracted/payload.vbs`
- Deobfuscated script: `decoded_payload.vbs`
- Flag: `HTB{ScR4MBL3D_VB_Scr1PT1NG}`

## 5. Troubleshooting

| Issue | Fix |
|-------|-----|
| ZIP won't open | Use password `hackthebox` |
| `Chr()` resolution produces garbage | Verify `(a*b)mod 256` arithmetic, not `+` |
| Chunks don't concatenate | Preserve chunk order (0→8); some use `*`/`xor` not just `+` |
| base64 decode fails | Ensure candidate string is valid base64 (length multiple of 4) |
