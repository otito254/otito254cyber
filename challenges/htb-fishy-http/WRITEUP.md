# WRITEUP :  HTB Fishy HTTP

**Challenge:** Fishy HTTP (Easy, 4.5, 260 XP)  
**Files:** `sustraffic.pcapng`, `smphost.exe`  
**Flag:** `HTB{Th4ts_d07n37_h77P_s73417hy_revSHELL}`  
**Status:** SOLVED

---

## Challenge Description

> I found a suspicious program on my computer making HTTP requests to a web server. Please review the provided traffic capture and executable file for analysis. (Note: Flag has two parts)

**Files:** `sustraffic.pcapng` (81,484 B), `smphost.exe` (67,515,744 B)  
**Challenge zip password:** `hackthebox`

---

## Part 1 :  PCAP Analysis

### Traffic Overview

The pcap contains 18 TCP streams between:

- **Client:** `10.142.0.4` (ephemeral ports)
- **Server:** `10.142.0.3:80` (BaseHTTP/0.6 Python/3.11.2)

### Stream Map

| Port | Direction | Method | Purpose |
|------|-----------|--------|---------|
| 49852 | Server → Client | GET response | HTML command (`whoami`) |
| 49853 | Client → Server | POST /submit_feedback | whoami output |
| 49854 | Server → Client | GET response | HTML command (`systeminfo`) |
| 49855 | Client → Server | POST /submit_feedback | systeminfo output |
| 49856 | Server → Client | GET response | HTML command (`type HTB{Th4ts_d07n37_`) |
| 49857 | Client → Server | POST /submit_feedback | flag Part 2 output |
| 49858 | Server → Client | GET response | HTML command (`echo 'you are hacked'`) |
| 49859 | Client → Server | POST /submit_feedback | echo output |
| 49860 | Server → Client | GET response | empty (117 B headers only) |

### POST Body Format

Each POST body is URL-encoded form data:

```
name=Test+User&feedback=<encoded-command-output>
```

The `feedback` value contains the base64-encoded command output, obfuscated by interleaving random dictionary words between each base64 character.

---

## Part 2 :  Binary Analysis

### File Identification

`smphost.exe` is a PE32+ .NET single-file bundle:

- **Format:** PE32+ console x86-64 .NET
- **Runtime:** `v4.0.30319`
- **Target:** `.NETCoreApp,Version=v8.0`
- **Compilation:** ReadyToRun native x64 (not CIL/IL)
- **COM descriptor:** Zeroed (metadata must be read manually)

### Metadata Structure

Located manually at file offset `0x937C08` (`BSJB` signature):

| Stream | Offset | Size |
|--------|--------|------|
| `#~` | `0x937C74` | `0x784` B |
| `#Strings` | `0x9383F8` | `0x8ec` B (160 strings) |
| `#US` | `0x938CE4` | `0x1438` B |
| `#GUID` | `0x93A11C` | `0x10` B |
| `#Blob` | `0x93A12C` | `0x3F8` B |

### Key Identifiers (from `#Strings` heap)

`tagHex`, `wordsDict`, `EncodeData`, `DecodeData`, `HexStringToBytes`, `ToBase64String`, `FromBase64String`, `HttpClient`, `FormUrlEncodedContent`, `Process`, `cmd.exe`, `Match`, `Regex`

### tagHex Mapping

The `tagHex` dictionary maps HTML tags to hex digits:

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

### Decompilation

The binary is ReadyToRun native x64 machine code, so managed decompilers (dnSpy, ilspycmd on the main assembly) produce no output. Decompilation succeeded by targeting `MyProject.dll` as the single-file bundle entry point via ilspycmd.

---

## Part 3 :  Encoding Schemes

### Server → Client: `DecodeData`

The server sends HTML responses containing shell commands encoded via `tagHex`. The client:

1. Extracts all non-`<li>` HTML tags from `<body>`
2. Concatenates their hex values
3. Converts hex→ASCII to recover the command

**Recovered commands:**

| Port | Hex | Command |
|------|-----|---------|
| 49852 | `77686f616d69` | `whoami` |
| 49854 | `73797374656d696e666f` | `systeminfo` |
| 49856 | `646972202626206364205c55736572735c70616b6379626572626f745c446f63756d656e74735c2026262074797065204854427b54683474735f6430376e33375f` | `dir && cd \Users\pakcyberbot\Documents\ && type HTB{Th4ts_d07n37_` |
| 49858 | `646972202626206364205c55736572735c70616b6379626572626f74202626206563686f2027796f7520617265206861636b656427203e206e6f7465732e747874` | `dir && cd \Users\pakcyberbot && echo 'you are hacked' > notes.txt` |

**Flag Part 1** :  The command on port 49856 references a file named `HTB{Th4ts_d07n37_`, giving the first flag fragment: `Th4ts_d07n37_`

### Client → Server: `EncodeData`

The client encodes command output as follows:

1. Base64-encode the command output
2. For each base64 character `c`:
   - If `c.lower()` is a key in `wordsDict`: output `c <random-word-starting-with-same-letter> `
   - Else (digit, `+`, `/`, `=`): output `c `

### Decoding Client Responses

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

**Decoded POST bodies:**

| Port | Decoded content | Flag part |
|------|----------------|-----------|
| 49853 | `windows-instanc\pakcyberbot` | |
| 49855 | systeminfo output | |
| 49857 | `dir C:\Temp` + `echo 'h77P_s73417hy_revSHELL}'` | **Part 2** |
| 49859 | `dir C:\Temp` output | |

**Flag Part 2** :  The command output on port 49857 contains `h77P_s73417hy_revSHELL`, giving the second flag fragment.

---

## Part 4 :  Flag Recovery

The flag is split into two parts:

| Part | Source | Value |
|------|--------|-------|
| Part 1 | Port 49856 server command (`type HTB{...`) | `Th4ts_d07n37_` |
| Part 2 | Port 49857 client command output | `h77P_s73417hy_revSHELL` |

**Full flag: `HTB{Th4ts_d07n37_h77P_s73417hy_revSHELL}`**

---

## Lessons Learned

1. **Don't assume a single flag part:** The challenge explicitly states "Flag has two parts." Part 1 was embedded in the server's command itself (a `type` command referencing a flag-named file), while Part 2 was returned as command output.

2. **Verify decoding by re-encoding:** The reconstructed base64 string was validated by re-encoding the decoded output and confirming an exact match :  this catches dropped or misread characters.

3. **ReadyToRun binaries resist decompilation:** Native x64 code cannot be decompiled by standard .NET tools; ilspycmd only worked by targeting the embedded `MyProject.dll` bundle entry point.

4. **Command encoding can hide the flag:** The flag fragment was hidden in a filename referenced by the server's command, not just in command output.
