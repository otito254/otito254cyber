# CTF Try Out 1434: Technical Writeup

**Event:** Hack The Box CTF Try Out 1434, Jeopardy format, public online arena  
**Team:** xforge, 1 player  
**Scope:** Authorized CTF arena only  
**Result at time of writing:** 10875 points, 13 of 38 flags, rank 400

## Overview

This event is a permanent practice arena with 38 scenarios across 11 categories. I joined as a solo team and worked the easiest paths first to build score and momentum. All thirteen solved scenarios are documented below. Flag values are withheld from public files.

## 1. Welcome to CTF (Warmup, 725 points)

The spawned instance was a Python Werkzeug web service. The onboarding page contained the flag in plain HTML text. This was a platform sanity check: spawn, read, submit.

## 2. It's Oops PM (Hardware, 850 points)

The attachment contained four VHDL files: `backdoor.vhdl`, `encryption.vhdl`, `key.vhdl`, and `tpm.vhdl`.

The top module wires a constant key into an XOR encryption block and a separate backdoor comparator. The backdoor compares the 16-bit input against a fixed bit pattern and sets its output high only on an exact match. The top module then outputs the key instead of the encrypted value.

I read the constant directly from `backdoor.vhdl`, spawned the service, and sent the binary pattern over the provided TCP endpoint. The service confirmed the backdoor and returned the flag.

**Defensive lesson:** a hidden comparison against a constant in synthesizable logic is a hardware backdoor. Review generated HDL and synthesized netlists for unused comparison paths.

## 3. Critical Flight (Hardware, 875 points)

The attachment was a set of KiCad Gerber files for a flight controller board. Rather than guess at netlists, I parsed the Gerber drawing commands and rendered each layer to a PNG with a small Python script.

The bottom copper layer contained vertical text that read as the flag prefix and first segment. The first inner copper layer contained the continuation in a rectangular fill pattern. Joining the two segments produced the flag.

**Defensive lesson:** copper layers are a valid place to hide data in PCB production files. Review all fabrication outputs, not just silkscreen, before release.

## 4. Dynastic (Crypto, 925 points)

`source.py` implemented a Caesar-like cipher where each alphabetic character was shifted forward by its index in the plaintext. Non-alphabetic characters were passed through unchanged but still incremented the index.

I reversed the operation by subtracting the index from each ciphertext character modulo 26, wrapped the recovered text in the required flag format, and submitted it. The plaintext explained the reference to the Trithemius cipher.

**Defensive lesson:** position-dependent substitution is still classical cryptography. It offers no security against known plaintext or simple statistical analysis.

## 5. Character (Misc, 950 points)

The spawned service asked for an index and returned exactly one character of the flag at that position. I scripted a socket client that requested successive indices, parsed each response, handled the interleaved prompts, and stopped when the service reported an out-of-range index. The full flag was reassembled from 104 responses.

**Defensive lesson:** rate limiting and per-session authentication would make this style of oracle impractical. Never expose an unbounded per-character read primitive.

## 6. Debug (Hardware, 925 points)

The attachment was a Saleae Logic 2 `.sal` capture containing two digital channels, TX and RX. The internal binary format is proprietary, so I used the official automation API.

I launched the Logic 2 AppImage with `--automation --automationPort 10430`, connected with the Python `logic2-automation` package, loaded the capture, and added the built-in Async Serial analyzer on RX at 115200 baud, 8 data bits, no parity, 1 stop bit, least significant bit first. Exporting the analyzer table produced a clean boot log.

Near the end of the log, three warning lines contained reference codes. Concatenating them in order produced the flag.

**Defensive lesson:** boot logs can leak secrets and internal identifiers. Treat serial debug output as sensitive and disable it in production builds.

## Metrics

| Scenario | Category | Points |
|---|---|---|
| Welcome to CTF | Warmup | 725 |
| It's Oops PM | Hardware | 850 |
| Critical Flight | Hardware | 875 |
| Dynastic | Crypto | 925 |
| Character | Misc | 950 |
| Debug | Hardware | 925 |
| Flag Command | Web | 925 |
| TimeKORP | Web | 925 |
| Jailbreak | Web | 875 |

## 7. Flag Command (Web, 925 points)

The spawned service was a terminal-style web game. `main.js` referenced an `availableOptions['secret']` entry, and `/api/options` exposed that hidden command in its JSON response. Posting the secret command to `/api/monitor` returned the flag.

**Defensive lesson:** do not ship hidden commands or flags in client-side JavaScript or unauthenticated API responses. Anything delivered to the browser is public.

## 8. TimeKORP (Web, 925 points)

`TimeModel.php` built a shell command from the `format` GET parameter and passed it to `exec`. The value was inserted inside single quotes, so closing the quote and appending a command gave direct command execution. A payload of `'; cat /flag; #` in the `format` parameter returned the flag.

**Defensive lesson:** never build shell commands from user input. Use language-level date formatting instead of invoking `date`, and apply strict allowlists if a subprocess is unavoidable.

## 9. Jailbreak (Web, 875 points)

The Pip-Boy firmware page posted XML to `/api/update`. The parser resolved external entities, and the `Version` field was reflected in the response message. Placing an external entity that read `/flag.txt` into `Version` returned the flag in the confirmation text.

**Defensive lesson:** disable DTD and external entity resolution in XML parsers. Reflecting parsed values into responses turns a blind parse into an in-band disclosure.

## Handling

Flags were saved only in local workspace files and submitted through the CTF platform. No flag value appears in this writeup.
