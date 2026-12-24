# ARMs Race :  POC (Working Exploit / Solver)

**Challenge:** ARMs Race  
**Platform:** Hack The Box (ktito254)  
**Target:** `154.57.164.74:35321`  
**Flag:** `HTB{un1c0Rn_0R_C4p5T0nE_0R_qeMU_5ubPR0cE55_0r_F0r90TTen_0Ld_R45berry_4NyTH1N9_BUt_n0_M4nu4LLy}`  

---

## 1. What this POC does

`solve.py` is a Python socket client that:
1. Connects to `154.57.164.74:35321`
2. Reads each level (`Level N/50: <hex ARM code>` + `Register r0:` prompt)
3. Parses the hex, converts to raw ARM-32 (little-endian) bytes
4. Emulates the code with **Unicorn** (`UC_ARCH_ARM`, ARM mode, little-endian)
5. Reads the final `r0` and submits it (decimal + newline)
6. Trims the buffer through the prompt and repeats for levels 1–50
7. Prints the flag from level 50

No manual computation :  all 50 levels are solved by emulation.

---

## 2. Prerequisites

```bash
python3 -c "import unicorn, capstone; print('deps ok')"
```

Host: Parrot OS 7.4. `unicorn` and `capstone` are installed system-wide.

---

## 3. How to Run

```bash
cd /home/scop/.hermes/cache/scratch/htb-armrace
python3 solve.py
```

Sample output (tail):

```
Level 48: r0 = 1403368632 (0x53a5b4b8)  [586 insns]
Level 49: r0 = 996956217 (0x3b6c5839)   [584 insns]
Level 50: r0 = 376971386 (0x1678207a)   [586 insns]
Reached level 50. Final buffer:
  HTB{un1c0Rn_0R_C4p5T0nE_0R_qeMU_5ubPR0cE55_0r_F0r90TTen_0Ld_R45berry_4NyTH1N9_BUt_n0_M4nu4LLy}
```

---

## 4. Solver Source (`solve.py`)

```python
import socket, re, sys
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_LITTLE_ENDIAN, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_PC

HOST = "154.57.164.74"
PORT = 35321
BASE = 0x10000

def emulate_r0(code):
    mu = Uc(UC_ARCH_ARM, UC_MODE_ARM | UC_MODE_LITTLE_ENDIAN)
    mu.mem_map(BASE, 0x20000)
    mu.mem_write(BASE, code)
    mu.reg_write(UC_ARM_REG_R0, 0)
    mu.reg_write(UC_ARM_REG_PC, BASE)
    steps = 0
    def hook(uc, address, size, user_data):
        nonlocal steps
        steps += 1
        if steps > 500000:
            raise Exception("too many steps")
        if address < BASE or address >= BASE + 0x20000:
            raise Exception("PC out of mapped range")
    mu.hook_add(UC_HOOK_CODE, hook)
    try:
        mu.emu_start(BASE, BASE + len(code) + 4)
    except Exception:
        pass
    return mu.reg_read(UC_ARM_REG_R0)

class Conn:
    def __init__(self):
        self.s = socket.create_connection((HOST, PORT), timeout=20)
        self.s.settimeout(20)
        self.buf = b""
    def fill(self):
        try:
            chunk = self.s.recv(65536)
        except socket.timeout:
            return False
        if not chunk:
            return False
        self.buf += chunk
        return True
    def wait_for_block(self):
        pat = re.compile(rb"Level (\d+)/50:\s*([0-9a-fA-F]+)\s*Register r0:")
        while True:
            if pat.search(self.buf):
                return True
            if not self.fill():
                return False
    def consume_through_prompt(self, m):
        full = re.compile(rb"Register r0:").search(self.buf, m.start())
        if full:
            self.buf = self.buf[full.end():]
        else:
            self.buf = self.buf[m.end():]
    def send(self, data):
        self.s.sendall(data)

def main():
    c = Conn()
    level = 0
    while True:
        if not c.wait_for_block():
            print("Server closed / timed out.")
            print(c.buf.decode("latin1", errors="replace")[-1500:])
            break
        text = c.buf.decode("latin1", errors="replace")
        pat = re.compile(r"Level (\d+)/50:\s*([0-9a-fA-F]+)\s*Register r0:")
        matches = list(pat.finditer(text))
        if not matches:
            break
        m = matches[-1]
        lvl = int(m.group(1))
        hexstr = m.group(2)
        level = lvl
        code = bytes.fromhex(hexstr)
        r0 = emulate_r0(code)
        print(f"Level {level}: r0 = {r0} (0x{r0:x})  [{len(code)//4} insns]", flush=True)
        c.consume_through_prompt(m)
        c.send((str(r0) + "\n").encode())
        c.fill()
        if level >= 50:
            print("Reached level 50. Final buffer:")
            print(c.buf.decode("latin1", errors="replace")[-2000:])
            break
    print("=== FINAL BUFFER TAIL ===")
    print(c.buf.decode("latin1", errors="replace")[-2500:])

if __name__ == "__main__":
    main()
```

---

## 5. Verification

- All 50 levels completed in a single run (instruction counts 119–586 per level).
- Decimal `r0` answers accepted by the server each level.
- Level 50 returned the flag and closed the connection.

**Verified flag:** `HTB{un1c0Rn_0R_C4p5T0nE_0R_qeMU_5ubPR0cE55_0r_F0r90TTen_0Ld_R45berry_4NyTH1N9_BUt_n0_M4nu4LLy}`

---

## 6. Files

- `solve.py` :  this POC solver
- `test_level1.py` :  offline Capstone disassembly + Unicorn smoke test for level 1
- `probe.py` :  raw socket capture helper
- `level1_raw.bin` :  saved capture of level 1
- `solve_out.txt` :  complete solver run log
- `RUNBOOK.md` / `WRITEUP.md` / `EXECUTIVE_REPORT.md` :  companion documentation
