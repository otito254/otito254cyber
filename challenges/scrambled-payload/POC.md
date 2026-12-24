# Scrambled Payload :  Proof of Concept

**Challenge:** Scrambled Payload  
**Flag:** `HTB{ScR4MBL3D_VB_Scr1PT1NG}`  

---

## 1. Purpose

This PoC deobfuscates `payload.vbs` statically, reconstructs the validation logic, and recovers the flag without executing the VBScript.

## 2. Deobfuscation + Solver (Python)

```python
#!/usr/bin/env python3
"""
Scrambled Payload solver.
Statically deobfuscates payload.vbs and recovers the flag.
"""
import re, base64

PAYLOAD = '/path/to/extracted/payload.vbs'

def resolve_chr(s):
    s = re.sub(r'Chr\(\((\d+)\*(\d+)\)mod 256\)',
               lambda m: chr((int(m.group(1)) * int(m.group(2))) % 256), s)
    s = re.sub(r'Chr\((\d+)\)', lambda m: chr(int(m.group(1))), s)
    return s

def decode_chunk(arr, off, op, n):
    out = []
    for i in range(n + 1):
        v = arr[i % len(arr)]
        if op == '+': c = (v + off) % 256
        elif op == '*': c = (v * off) % 256
        elif op == 'xor': c = (v ^ off) % 256
        out.append(chr(c))
    return ''.join(out)

code = open(PAYLOAD).read()

# --- Stage 1: outer base64 blob ---
blob = re.search(r'A\.text\s*=\s*"([A-Za-z0-9+/]{80,}={0,2})"', code).group(1)
layer0 = base64.b64decode(blob).decode()

# --- Stage 2: 9 scramble chunks ---
chunk_re = re.compile(
    r'for i=0to\s*(\d+):d=d\+Chr\(\(Array\(([^)]*)\)\s*\(i\)\s*([+\*]|xor)\s*(\d+)\s*\)\s*mod\s*256\)'
)
chunks = chunk_re.findall(layer0)
full = ''
for lim, arr_str, op, off in chunks:
    arr = [int(x) for x in arr_str.split(',') if x.strip()]
    full += decode_chunk(arr, int(off), op, int(lim))

# --- Resolve remaining Chr() ---
full = resolve_chr(full)

# --- The three RegExp patterns (reconstructed) ---
p1 = r'^.{36}$'
p2 = r'^[{Sp][F7H][R1t][CHG][ze5][1na][D7N][jGJ][U}r][kBj][RSq][ZEN][3WQ][k9q][Kw9][XzV][WkR][FLi][m94][HW2][dQT][r{l][9}t][tpT][B8Y][A13][TI0][M7x][EZU][yFb][Quh][BRx][TsA][kQJ][3Xd][r39]$'
p3 = r'^[WoS][cFe][_yR][CzE][Xce][1HN][OYN][vTj][uDU][MYj][Rr7][GN4][tEQ][8kd][wnr][zpI][5Ra][F2x][9hP][xeW][9JQ][lRF][9ai][j7T][UVY][c3F][enI][fwx][vUH][xXF][Q1{][EVx][5TX][Fki][Zdw][of9]$'

# --- Solve: intersect char classes at each position ---
def tokenize(pat):
    inner = pat[1:-1]  # strip ^ and $
    sets, i = [], 0
    while i < len(inner):
        if inner[i] == '[':
            j = inner.index(']', i)
            sets.append(set(inner[i+1:j])); i = j + 1
        else:
            sets.append({inner[i]}); i += 1
    return sets

t2, t3 = tokenize(p2), tokenize(p3)
S = ''.join(sorted(t2[i] & t3[i])[0] for i in range(len(t2)))

# --- Recover flag ---
flag = base64.b64decode(S).decode()
print(f'[+] Target base64 string: {S}')
print(f'[+] FLAG: {flag}')
assert flag == 'HTB{ScR4MBL3D_VB_Scr1PT1NG}'
```

### Expected Output

```
[+] Target base64 string: SFRCe1NjUjRNQkwzRF9WQl9TY3IxUFQxTkd9
[+] FLAG: HTB{ScR4MBL3D_VB_Scr1PT1NG}
```

## 3. Verification

- `base64.b64encode("HTB{ScR4MBL3D_VB_Scr1PT1NG}".encode()).decode()` = `SFRCe1NjUjRNQkwzRF9WQl9TY3IxUFQxTkd9` (36 chars)
- The encoded string satisfies all three payload patterns (`^.{36}$`, P2, P3).
- Flag confirmed: `HTB{ScR4MBL3D_VB_Scr1PT1NG}`

## 4. Notes

- The VBScript was never executed; all analysis was static.
- The `xor` chunk (chunk 5) must be handled with `(v ^ off) % 256`, not just `+`/`*`.
- Array indexing in the scramble chunks is cyclic: `arr[i % len(arr)]`.
