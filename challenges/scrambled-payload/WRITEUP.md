# Scrambled Payload :  Technical Writeup

**Challenge:** Scrambled Payload  
**Platform:** Hack The Box (Challenges)  
**Difficulty:** Very Easy  
**Category:** Malware Analysis / VBScript Deobfuscation  
**Flag:** `HTB{ScR4MBL3D_VB_Scr1PT1NG}`  

---

## 1. Challenge Overview

The challenge provides a password-protected ZIP (`hackthebox`) containing `payload.vbs` :  a 60 KB obfuscated VBScript recovered from a malware campaign. The scenario states the payload "seems to do nothing, maybe it is targeting a specific device." The goal is to determine the target, which is the flag.

## 2. Obfuscation Analysis

### 2.1 String Building via `Chr((a*b)mod 256)`

Object names are constructed at runtime using arithmetic, avoiding literal strings:

```
Set A = CreateObject(Chr((211*95)mod 256)&Chr((187*169)mod 256)&...)
```

For example, `Chr((211*95)mod 256)` = `Chr(20045 mod 256)` = `Chr(53)` = `'5'`... combined these form `MSXML2.DOMDocument.3.0`, `ADODB.Stream`, `WScript.Network`, etc.

### 2.2 Stage 1: Base64 Decode + Execute

The script stores a base64 blob in `A.text`, decodes it through an MSXML `base64` element (`dataType = bin.base64`), writes the binary to an `ADODB.Stream`, reads it back as text, and `Execute`s it:

```
A.text = "<base64 blob>"
B.Write A.nodeTypedValue   ' binary
B.Type = 2                 ' text
Execute B.ReadText         ' run decoded layer
```

### 2.3 Stage 2: Nine Scramble Chunks

The decoded layer contains 9 chunks, each rebuilding and executing a fragment:

```
d="":for i=0to N:d=d+Chr((Array(arr)(i) OP OFF)mod 256):Next:Execute d
```

| Chunk | N | Op | OFF | Purpose |
|-------|---|-----|-----|---------|
| 0 | 267 | `+` | 196 | `Set b=CreateObject("ADODB.Stream"):b.Type=2` |
| 1 | 168 | `+` | 241 | `b.CharSet="us-ascii"` |
| 2 | 884 | `*` | 117 | `b.WriteText(WScript.Network.ComputerName)...Set n=...base64` |
| 3 | 249 | `*` | 65 | `n.dataType="bin.base64":n.nodeTypedValue=b.Read` |
| 4 | 700 | `*` | 103 | `r.Pattern="^.{36}$"` (length check) |
| 5 | 3042 | `xor` | 183 | `r.Pattern="^[WoS][cFe]...[of9]$"` |
| 6 | 6611 | `*` | 33 | `r.Pattern="[{Sp][F7H]...[r39]$"` + test |
| 7 | 44 | `*` | 119 | duplicate test |
| 8 | 139 | `*` | 23 | `MsgBox("Correct!")` |

Each chunk decodes via cyclic array indexing: `chr((arr[i % len(arr)] OP off) % 256)`.

## 3. Deobfuscated Logic

After resolving all `Chr()` expressions, the script:

1. Creates an `ADODB.Stream`, writes `WScript.Network.ComputerName` (ASCII), rewinds, switches to binary, reads bytes.
2. Feeds bytes to an MSXML `base64` element; `n.text` = base64(computer name).
3. Creates a `RegExp` and tests `n.text` against three patterns. Any failure → `WScript.Quit`.
4. All pass → `MsgBox("Correct!")`.

The three patterns:
- **P1:** `^.{36}$` :  base64 string must be 36 characters.
- **P2:** `^[{Sp][F7H][R1t][CHG][ze5][1na][D7N][jGJ][U}r][kBj][RSq][ZEN][3WQ][k9q][Kw9][XzV][WkR][FLi][m94][HW2][dQT][r{l][9}t][tpT][B8Y][A13][TI0][M7x][EZU][yFb][Quh][BRx][TsA][kQJ][3Xd][r39]$`
- **P3:** `^[WoS][cFe][_yR][CzE][Xce][1HN][OYN][vTj][uDU][MYj][Rr7][GN4][tEQ][8kd][wnr][zpI][5Ra][F2x][9hP][xeW][9JQ][lRF][9ai][j7T][UVY][c3F][enI][fwx][vUH][xXF][Q1{][EVx][5TX][Fki][Zdw][of9]$`

## 4. Solving for the Target

The target `n.text` (base64 of computer name) must satisfy P1 (length 36), P2, and P3 simultaneously. Intersecting the allowed character set at each of the 36 positions across P2 and P3 yields a unique string:

```
S = SFRCe1NjUjRNQkwzRF9WQl9TY3IxUFQxTkd9
```

Verification:
- `len(S) == 36` ✓ (P1)
- `S` matches P2 ✓
- `S` matches P3 ✓

Decoding:
```python
import base64
base64.b64decode("SFRCe1NjUjRNQkwzRF9WQl9TY3IxUFQxTkd9").decode()
# 'HTB{ScR4MBL3D_VB_Scr1PT1NG}'
```

The target computer name is `HTB{ScR4MBL3D_VB_Scr1PT1NG}` :  the flag.

## 5. Verification

A Python reproduction of the deobfuscation confirmed:
- base64(`HTB{ScR4MBL3D_VB_Scr1PT1NG}`) = `SFRCe1NjUjRNQkwzRF9WQl9TY3IxUFQxTkd9`
- The encoded string matches all three regex patterns from the payload.
- Flag: `HTB{ScR4MBL3D_VB_Scr1PT1NG}`

## 6. Tools Used

- `unzip` :  extract password-protected ZIP (`hackthebox`)
- Python 3 :  base64 decode, `Chr()`/`Array()` scramble-chunk decoding, `RegExp` simulation, flag verification

## 7. Key Takeaway

The payload is a fingerprinted malware sample that only activates on a device whose computer name equals the flag. Static deobfuscation :  without executing the script :  recovered the target and the flag.
