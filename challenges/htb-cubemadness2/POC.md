# CubeMadness2 :  POC.md

## Proof of Concept

### Flag
The image text is `HTB{O8FUSC473D_4ND_UNKNOWN}` per Tesseract, but the font
renders `O` and `0` identically, so the exact mix is ambiguous. All-`O` and
all-`0` were rejected by HTB; the two remaining candidates are:

- `HTB{O8FUSC473D_4ND_UNKN0WN}` (A: first O, second 0) :  most likely
- `HTB{08FUSC473D_4ND_UNKNOWN}` (B: first 0, second O)

`solve.py` prints all four combinations so the correct mix can be submitted.

### Files
- `solve.py` :  end-to-end solver (Cpp2IL → cctor blob → XOR decode → PNG carve → OCR → O/0 candidate generation)
- `flag.png` :  extracted 1280×720 flag image (14,639 bytes)

### Working Exploit

**File:** `/home/scop/Documents/htb-cubemadness2/solve.py`

The solver runs Cpp2IL on the game, extracts the 19,992-byte initializer from
the `<PrivateImplementationDetails>{9BE6900D-...}.a` static constructor,
XOR-decodes it with `blob[i] ^ (i & 0xff) ^ 0xAA`, carves the base64 PNG,
decodes it, and OCRs it. The OCR step reads the font's dotted glyphs as `O`.
The solver prints the all-zero correction and the four O/0 combinations; the
all-`O` and all-`0` readings were rejected by HTB, leaving candidates A and B.

The key correction function (the rest of the pipeline is in `solve.py`):

```python
def fix_dotted_zeros(png_path, text):
    """Correct OCR's O -> 0 using the centre dots that mark this font's zeros."""
    from PIL import Image
    from collections import deque

    im = Image.open(png_path).convert("L")
    bw = im.point(lambda p: 255 if p > 60 else 0)
    bbox = bw.getbbox()
    if bbox is None:
        return text
    x0, y0, x1, y1 = bbox
    px = bw.load()
    seen = bytearray((x1 - x0) * (y1 - y0))
    comps = []

    def idx(x, y):
        return (y - y0) * (x1 - x0) + (x - x0)

    for y in range(y0, y1):
        for x in range(x0, x1):
            if px[x, y] == 0 or seen[idx(x, y)]:
                continue
            q = deque([(x, y)])
            seen[idx(x, y)] = 1
            pix = []
            while q:
                cx, cy = q.popleft()
                pix.append((cx, cy))
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        nx, ny = cx + dx, cy + dy
                        if x0 <= nx < x1 and y0 <= ny < y1 and px[nx, ny] and not seen[idx(nx, ny)]:
                            seen[idx(nx, ny)] = 1
                            q.append((nx, ny))
            xs = [p[0] for p in pix]
            ys = [p[1] for p in pix]
            comps.append((min(xs), min(ys), max(xs) + 1, max(ys) + 1, len(pix)))

    glyphs, dots = [], []
    for gx0, gy0, gx1, gy1, area in comps:
        w, h = gx1 - gx0, gy1 - gy0
        if 3 <= w <= 6 and 3 <= h <= 6 and 8 <= area <= 30:
            dots.append((gx0, gy0, gx1, gy1, area))
        elif h >= 10 or (w >= 15 and h <= 6 and area > 50):
            glyphs.append((gx0, gy0, gx1, gy1, area))
    glyphs.sort()

    if len(glyphs) != len(text):
        return text

    dotted = set()
    for dx0, dy0, dx1, dy1, area in dots:
        cx, cy = (dx0 + dx1) / 2, (dy0 + dy1) / 2
        for i, (gx0, gy0, gx1, gy1, area) in enumerate(glyphs):
            if gx0 <= cx < gx1 and gy0 <= cy < gy1:
                dotted.add(i)
                break

    chars = list(text)
    for i in sorted(dotted):
        if chars[i] in "Oo":
            chars[i] = "0"
    return "".join(chars)
```

The main flow calls `ocr()` and `fix_dotted_zeros()`, then prints both plus the
four O/0 combinations.

### Execution
```bash
cd /home/scop/Documents/htb-cubemadness2
python3 solve.py "/home/scop/.hermes/cache/scratch/cubemadness2/CubeMadness2"
```

**Actual output** (Cpp2IL analysis log omitted; the solver then parses the
`PrivateImplementationDetails` cctor dump, XORs the 19,992-byte blob, carves
the base64 PNG, OCRs it, and prints the all-zero correction and the four O/0
combinations):

```
[+] blob 19992 bytes, decoded 19992, PNG 14639 bytes
[+] OCR: HTB{O8FUSC473D_4ND_UNKNOWN}
[+] all-zero candidate: HTB{08FUSC473D_4ND_UNKN0WN}
[+] candidates (font renders O/0 identically):
  HTB{O8FUSC473D_4ND_UNKNOWN}
  HTB{O8FUSC473D_4ND_UNKN0WN}
  HTB{08FUSC473D_4ND_UNKNOWN}
  HTB{08FUSC473D_4ND_UNKN0WN}
```

### Verification
- The solver reruns from the extracted game files and prints the OCR, the
  all-zero correction, and the four O/0 combinations.
- `flag.png` is a valid 1280×720 PNG (14,639 bytes).
- The image contains two 4x4 centre dots (area 16) at x≈412 and x≈891, at the
  centres of the first and `UNKNOWN` glyphs; they are the font's zero/O marker,
  but the font does not distinguish `O` from `0`.
- Tesseract `--psm 6/7/11` reads the dotted glyphs as `O`, producing the all-`O`
  reading; `fix_dotted_zeros()` produces the all-zero reading. Both were
  rejected by HTB, so the two mixes remain:
  `HTB{O8FUSC473D_4ND_UNKN0WN}` (A) and `HTB{08FUSC473D_4ND_UNKNOWN}` (B).
- The leet reading is consistent for either mix: `O8FUSC473D`/`08FUSC473D` =
  "Obfuscated" (`8`=b, `4`=a, `7`=t, `3`=e), `4ND` = "And", and
  `UNKNOWN`/`UNKN0WN` = "Unknown".

### Required Dependencies
```bash
# Cpp2IL 2022.0.7 Linux binary
curl -L -o /tmp/cpp2il \
  https://github.com/SamboyCoding/Cpp2IL/releases/download/2022.0.7/Cpp2IL-2022.0.7-Linux
chmod +x /tmp/cpp2il

# OCR and image handling
sudo apt install tesseract-ocr
pip install pillow

# Python stdlib plus Pillow (no other pip packages required)
```