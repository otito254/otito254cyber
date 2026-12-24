# EXECUTIVE REPORT :  HTB Fishy HTTP

**Challenge:** Fishy HTTP (Easy, 4.5, 260 XP)  
**Files analyzed:** `sustraffic.pcapng`, `smphost.exe`  
**Flag recovered:** `HTB{Th4ts_d07n37_h77P_s73417hy_revSHELL}`  
**Status:** SOLVED

---

## Summary

The Fishy HTTP challenge involves analyzing a suspicious program (`smphost.exe`) and its network traffic (`sustraffic.pcapng`) to recover a two-part flag. The program establishes a covert command-and-control channel over HTTP:

1. The **server** sends HTML responses containing encoded shell commands.
2. The **client** decodes the commands, executes them via `cmd.exe`, and POSTs the output back to the server.
3. The command output is **base64-encoded and obfuscated** by interleaving random dictionary words between each base64 character.

By extracting the four POST request bodies from the packet capture, decoding the server's HTML-encoded commands, and reversing the client's response encoding, both flag parts were recovered :  Part 1 from the command itself on port 49856, Part 2 from the command output on port 49857.

---

## Key Findings

| Item | Detail |
|------|--------|
| Client IP | `10.142.0.4` |
| Server IP:Port | `10.142.0.3:80` |
| Server software | BaseHTTP/0.6 Python/3.11.2 |
| Total TCP streams | 18 |
| POST requests | 4 (ports 49853, 49855, 49857, 49859) |
| Flag Part 1 | `Th4ts_d07n37_` (server command filename, port 49856) |
| Flag Part 2 | `h77P_s73417hy_revSHELL` (command output, port 49857) |
| Flag | `HTB{Th4ts_d07n37_h77P_s73417hy_revSHELL}` |

---

## Methodology

1. **PCAP extraction:** Reassembled TCP streams from `sustraffic.pcapng` using scapy; extracted POST request bodies containing `name=Test+User&feedback=<encoded-data>`.

2. **Binary analysis:** Decompiled `smphost.exe` via ilspycmd (targeting `MyProject.dll` as the single-file bundle entry point). Identified `EncodeData`/`DecodeData` functions, `tagHex` mapping, and `wordsDict`.

3. **Server command decoding:** Decoded HTML tag sequences via `tagHex` mapping (cite→0, h1→1, ..., blockquote→f). Recovered four shell commands: `whoami`, `systeminfo`, `type HTB{Th4ts_d07n37_`, and `echo 'you are hacked' > notes.txt`.

4. **Client response decoding:** Determined that `EncodeData` base64-encodes output and interleaves each base64 character with a random dictionary word starting with the same letter. Decoding takes the first character of each space-separated token to reconstruct the base64 string, then base64-decodes it.

5. **Flag recovery:** Decoded all four POST bodies. Port 49856's command revealed Part 1 (`Th4ts_d07n37_`). Port 49857's command output revealed Part 2 (`h77P_s73417hy_revSHELL`).

---

## Conclusion

The challenge demonstrates a simple but effective covert C2 channel using HTTP with custom encoding. The flag `HTB{Th4ts_d07n37_h77P_s73417hy_revSHELL}` was successfully recovered by reversing both the server's tagHex encoding and the client's base64 + dictionary-word interleaving encoding.
