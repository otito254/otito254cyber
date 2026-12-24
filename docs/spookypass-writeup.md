# SpookyPass :  Technical Writeup (Public Copy)

**Platform:** Hack The Box · **Category:** Reversing · **Difficulty:** Very Easy · **Reward:** 100 XP
**Target:** shipped challenge binary (`pass`), no live instance
**Captured:** 2026-12-09 · **Flag:** withheld in this public copy

> Authorized lab work. This documents a Hack The Box challenge used for practice; the techniques are for authorized testing only.

> This is a sanitized public copy. The password and flag values are intentionally omitted. The full chain was verified locally against the shipped binary; the local working record retains the captured values.

## 1. Summary

The challenge archive contains a single x86-64 ELF executable, `pass`. It is a
password checker: it reads a line from stdin, strips the newline, and compares it
with a password stored in plaintext in `.rodata`. If the comparison succeeds, it
builds the flag from an array of 26 little-endian `uint32` values in `.data` and
prints the result.

There is no network service, no exploit payload and no live target. The binary
contains everything needed: `strings` recovers the password, and a short ELF
parser recovers the flag without executing the checker. The flag is not hidden by
strong encryption; it is stored as numbers, which `strings` does not show as a
contiguous printable string.

## 2. Provided files and deployment

The archive contains:

```
rev_spookypass/
└── pass          ELF 64-bit LSB PIE executable, x86-64, dynamically linked,
                 not stripped, 15,912 bytes
```

SHA-256:

```
717409ebbd5e006a6ef01d6a05c6eb57275f5e48a3c4dbf4bc8b0454d4bf0b51  pass
```

The archive password is the standard HTB zip password (`hackthebox`). The binary
is not included in this public repository; the PoC expects the challenge binary
as `./pass` in the working directory.

## 3. Static analysis

### 3.1 File identification and strings

`file pass` identifies an ELF64 PIE executable for x86-64, dynamically linked,
with a stack canary and not stripped. `strings -a pass` shows the banner, the
prompt, the password and the rejection message. The password is an ordinary C
string in `.rodata` at `0x2080`:

```
<password redacted in this public copy>
```

No decoding or brute force is required. The password is the challenge's entire
“secret” at the application layer.

### 3.2 main: the check and the success path

`main` does the following:

1. Print the banner and the prompt.
2. `fgets(buf, 0x80, stdin)`.
3. `strchr(buf, '\n')`; if found, replace it with `\0` to trim the newline.
4. `strcmp(buf, password_at_0x2080)`.
5. If the comparison is non-zero, print `You're not a real ghost; clear off!` and return.
6. If the comparison is zero, loop from `0` through `0x19` (26 iterations),
   copying one byte from each little-endian `uint32` in the `parts` array at
   `.data:0x4060` into a stack buffer, then call `puts` on that buffer.

The key instructions are:

```asm
1250: call   strcmp
1255: test   eax,eax
1257: jne    12c2                  ; wrong password path
...
1274: mov    eax,[rbp-0xbc]        ; loop index
127c: lea    rdx,[rax*4]
1284: lea    rax,[rip+0x2dd5]      # 4060 <parts>
128b: mov    eax,[rdx+rax]
1298: mov    [rbp+rax-0xb0],dl     ; copy one byte per uint32
129f: add    [rbp-0xbc],1
12ac: cmp    eax,0x19
12af: jbe    1274
...
12bb: call   puts
```

The loop runs 26 times, copying 26 bytes. The array is 25 flag characters plus a
NUL terminator. The flag text itself is not stored as a printable string; it is
stored as 26 consecutive 32-bit integers in `.data`.

### 3.3 Locating the integer array

The ELF sections are:

| Section | vaddr | File offset | Size |
|---|---|---|---|
| `.rodata` | `0x2000` | `0x2000` | `0xdc` |
| `.data` | `0x4040` | `0x3040` | `0x88` |

Because `.data` starts at vaddr `0x4040` and file offset `0x3040`, the `parts`
array at vaddr `0x4060` is at file offset `0x3060`. Reading 26 little-endian
`uint32` values and masking each to one byte yields the flag bytes, with the
final NUL terminating the string.

## 4. Exploitation

### 4.1 Dynamic check

Run the checker with the recovered password:

```bash
printf '%s\n' '<password>' | ./pass
```

The success path prints the banner, the “Welcome inside!” line and the flag. The
wrong-password path prints the rejection message and exits without the flag.
This confirms the password and the success path, but it does not by itself explain
where the flag comes from.

### 4.2 Static extraction

The included `spookypass-poc.py` maps the virtual address through the ELF program
headers and reads the integer array. A minimal version is:

```python
import struct

data = open("pass", "rb").read()
vals = struct.unpack_from("<26I", data, 0x3060)
raw = bytes(v & 0xFF for v in vals)
print(raw.split(b"\0", 1)[0].decode())
```

The output is the flag; the value is withheld in this public copy. The full PoC
does not hard-code the flag: it reads the binary and extracts the array, so it
works against the shipped challenge file.

### 4.3 Result

Static extraction and the dynamic run agree. The flag was captured and verified
locally; the value is withheld in this public copy, and the local working record
retains it.

## 5. Verification matrix

| Test | Result |
|---|---|
| `file pass` | ELF64 PIE, x86-64, dynamically linked, not stripped |
| `strings -a pass` | Recovers the plaintext password from `.rodata` |
| `objdump --disassemble=main` | Shows the `strcmp` check and the 26-iteration `parts` loop |
| Static extraction of `.data:0x4060` | Recovers the flag bytes |
| Dynamic run with the password | Prints the flag |
| Dynamic run with a wrong password | Prints the rejection message, no flag |

## 6. Remediation

- **Do not ship secrets or flags in client-side binaries.** A flag or password in
  an executable is recoverable by anyone with the file. Keep verification and
  flag checks server-side.
- **Do not treat data-layout obfuscation as a security control.** Storing a flag
  as an integer array is not encryption; a short parser recovers it. If secrecy
  is required, use real cryptography with keys that are not shipped to the
  client, or keep the secret on a server.
- **Strip only for incidental information.** Symbol removal can make static
  analysis slightly harder, but it does not protect intentional secrets. Do not
  rely on it as the only control.
- **Least privilege and file access.** For a real deployment, run the process with
  the minimum permissions and keep flags and secrets outside its reachable files.

## 7. Takeaways

- `strings` is the first tool for a binary challenge, but it only finds printable
  contiguous strings. Numeric data, encoded blobs and structured arrays need a
  disassembler or a parser.
- A small `strcmp` checker can be fully solved statically; the presence of a
  success path is enough to locate the secret-producing code.
- “Obfuscation” by changing the representation of a value is not the same as
  protecting it. If the value must be recoverable by the program, it is recoverable
  by an analyst.
- Public writeups should redact credentials and flags even when the method is the
  useful part. The offsets, control flow and extraction logic teach the technique
  without handing over the answer.

## Appendix A :  exact offsets and mapping

| Item | Value |
|---|---|
| Password string | `.rodata` vaddr `0x2080` |
| `parts` array | `.data` vaddr `0x4060`, file offset `0x3060` |
| Array length | 26 `uint32` values (25 characters + NUL) |
| Loop bound | `0x19` inclusive (26 iterations) |
| `.data` mapping | vaddr `0x4040` → file offset `0x3040` |

## Appendix B :  note on this public copy

The password and flag values are omitted. The method, offsets and control flow
are preserved so the technique can be reproduced against the shipped challenge
binary. The local working record contains the captured values.

## Appendix C :  verification environment

- Challenge zip extracted with its standard HTB password (`hackthebox`).
- Local analysis: `file`, `sha256sum`, `strings`, `objdump`, and a Python ELF
  reader. No live target or network service was involved.
- PoC: `spookypass-poc.py` (included), run against the extracted `pass` binary.
- The binary is not included in the public repository; the PoC expects it as
  `./pass` in the working directory.