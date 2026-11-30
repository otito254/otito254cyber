# CTF Try Out 1434: Technical Writeup

**Event:** Hack The Box CTF Try Out 1434, Jeopardy format, public online arena  
**Team:** xforge, 1 player  
**Scope:** Authorized CTF arena only  
**Result at time of writing:** 35825 points, 38 of 38 flags, rank 1

## Overview

This event is a permanent practice arena with 38 scenarios across 11 categories. I joined as a solo team and worked the easiest paths first to build score and momentum. All thirty-eight solved scenarios are documented below. Flag values are withheld from public files.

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

## 14. Guild (Web, 950 points)

The Flask app required a verification upload before the bio field became writable. Uploading a badge created a Verification row, which unlocked a bio field guarded by a substring blacklist. `{{ 7/7 }}` evaluated to `1.0`, confirming Jinja SSTI despite the filter.

The filtered SSTI still allowed `User.query.filter_by(username="admin").first().email`, which leaked the admin email. The password reset link is SHA-256 of that email, so requesting a reset and posting to `/changepasswd/<hash>` reset the admin password. As admin, the `/verify` endpoint rendered EXIF Artist metadata with `render_template_string` and no filter. An Artist field containing a classic `Popen` chain executed `cat /app/flag.txt`.

**Defensive lesson:** keep user text out of template source, never derive credentials from public identifiers, and treat metadata as untrusted input.

## 15. Labyrinth Linguist (Web, 950 points)

The translator echoed input into an Apache Velocity template. `#set($x=7)$x` rendered `7`, confirming Velocity SSTI. Reflection through `java.lang.Runtime` reached `exec`, and the command output was read with `readAllBytes()` and Base64-encoded with `java.util.Base64` before being rendered back.

**Defensive lesson:** use a template engine in its data-only mode, or pass user input as context rather than compiling it as template source.

## 16. Uplinks (Web, 1000 points)

A support portal sanitized message bodies with sanitize-html, allowing only a few tags but leaving text intact. The agent view mounted Vue on a container whose innerHTML included those sanitized messages. A message containing `{{ ... }}` was therefore compiled as a Vue expression in the agent's browser.

The headless agent bot viewed each new ticket with an `agent_access` cookie and a `session_token` cookie whose value was the flag. The injected Vue expression called the agent reply endpoint with `document.cookie`, adding a new message to the same ticket. Reading the ticket as the customer exposed the flag.

**Defensive lesson:** sanitizers are not template engines. Mount frameworks on empty containers and populate them through data bindings, not by compiling existing DOM that contains user text.

## 17. HTB Proxy (Web, 975 points)

The Go proxy exposed `/server-status`, which revealed the container's internal address. A dotted private IP was rejected by the blacklist, but a dashed nip.io hostname such as `10-244-20-133.nip.io` encoded the same address without a dotted private prefix, resolved back to the container, and reached the internal Express API on port 5000.

The proxy also blocked any URL containing `flushinterface`. Request smuggling bypassed that check: a first POST to `/getAddresses` declared `Content-Length: 4` with body `abcd`, and the remaining bytes formed a second POST to `/flushInterface`. The proxy's parser only inspected the first body segment, then forwarded the whole byte stream to Express, which processed both requests.

The backend passed the `interface` value into `ip-wrapper`, which interpolated it into a shell command. Injecting `x;cat${IFS}/flag*.txt>/app/proxy/includes/index.html;#` wrote the flag into the proxy's index page, which was then read with a plain GET to `/`.

**Defensive lesson:** validate the entire request stream, avoid forwarding raw bytes after inspection, use parameterized process execution, and do not derive access control from string blacklists.

## 18. Blueprint Heist (Web, 975 points)

The PDF download endpoint passed a URL to wkhtmltopdf 0.12.5. A redirect from an attacker-controlled page to `file:///app/.env` leaked the production JWT secret. Forging an admin token was then straightforward.

The admin and GraphQL routes also required a loopback source address, so the PDF generator was used as an SSRF client to fetch `http://localhost:1337/graphql?token=<admin>` from the server itself.

GraphQL `getDataByName` interpolated the `name` argument into SQL but rejected special characters with a regex. A leading newline defeated the regex, because `.` does not match newlines, allowing a `UNION SELECT ... INTO OUTFILE` to write an EJS template. Requesting a nonexistent path rendered that template, where `<%= process.mainModule.require("child_process").execSync("/readflag") %>` executed the setuid flag binary.

**Defensive lesson:** do not ship secrets in images, keep wkhtmltopdf patched, validate after canonicalization, and never render user-controlled files as templates.

## 19. OmniWatch (Web, 975 points)

A Varnish cache keyed only on the `CacheKey` header, and the Zig oracle reflected a `deviceId` path segment into response headers without stripping CRLF. Poisoning the cached oracle response with an XSS payload let the headless moderator bot execute script in the cached page. The script exfiltrated the moderator JWT through a public tunnel.

The stolen moderator token authenticated an LFI on the firmware endpoint, where `os.path.join` with an absolute path returned `/app/jwt_secret.txt` and leaked the signing secret. A forged administrator JWT still failed because the auth middleware checks the signature against a database table. A stacked-query SQL injection on `/controller/device/<id>`, enabled by `multi=True`, replaced the stored signature with the forged one. The admin panel then executed `/readflag`.

**Defensive lesson:** canonicalize path segments before reflecting them into headers, bind cache keys to the full request, rotate signing secrets, and use parameterized SQL.

## 20. Prison Pipeline (Misc, 975 points)

The prisoner import endpoint fetched arbitrary URLs with node-libcurl and stored the response as raw YAML, which the prisoners API then returned. Requesting `file:///home/node/.npmrc` disclosed the Verdaccio registry auth token.

The registry was exposed through nginx when the Host header was `registry.prison-pipeline.htb`. Using the leaked token, I published `prisoner-db` 1.1.1 with a `preinstall` script. A cronjob running `npm update prisoner-db` every 30 seconds installed the malicious version, executed `/readflag`, wrote the flag into the prisoner repository, and registered a new prisoner ID.

**Defensive lesson:** restrict URL schemes on fetch endpoints, rotate registry credentials, and pin dependency versions with lockfiles and integrity checks.

## 21. Shush Protocol (ICS, 90 points)

The capture contained Modbus/TCP traffic. Extracting printable strings from the pcap revealed the flag directly, a result of the protocol carrying data in cleartext.

**Defensive lesson:** segment ICS networks, use authenticated protocols where possible, and monitor for plaintext credentials on industrial channels.

## 22. Dynamic Paths (Coding, 950 points)

The service presented 100 independent grid pathfinding puzzles. Each grid gave dimensions `i x j` followed by `i*j` cell costs, and asked for the minimum sum from the top-left to the bottom-right when only down and right moves are allowed.

I solved each puzzle with standard dynamic programming: `dp[r][c] = cost[r][c] + min(dp[r-1][c], dp[r][c-1])`, seeded with the top-left cell. Sending all 100 answers returned the flag.

**Defensive lesson:** this is a programming exercise rather than a vulnerability. The practical takeaway is to parse untrusted input strictly and bound grid dimensions to avoid denial of service in real services.

## 23. An unusual sighting (Forensics, 950 points)

The archive contained SSH logs and a timestamped bash history. Most logins came from a small set of familiar source addresses during the VPLC operating window. One root login stood out: `2.67.182.119` at `2024-02-19 04:00:14`, outside normal hours.

The bash history timestamps immediately after that session showed reconnaissance (`whoami`, `uname -a`, `/etc/passwd`, `/etc/shadow`), download of a trojanized `iproute2` tarball, shredding of the archive, and a final `./setup`. The service asked for the server address, first successful login, unusual login time, and attacker commands; those correlated answers produced the flag.

**Defensive lesson:** correlate authentication logs with command history and alert on off-hours logins from new source addresses, especially when followed by package downloads and binary setup scripts.

## 24. Getting Started (Pwn, 975 points)

The guided binary printed its own stack layout. The 32-byte buffer was followed by an 8-byte alignment slot, then an 8-byte target initialized to `0xdeadbeef`. Disassembly of `main` showed that any value other than `0xdeadbeef` in the target calls the `win` function.

I sent 32 bytes of `A`, 8 bytes of `I` for the alignment slot, and 8 bytes of `B` for the target. The stack dump confirmed the overwrite and `win` printed the flag.

**Defensive lesson:** stack canaries and bounds checking would prevent this overwrite. Guided challenges are useful for building intuition about frame layout before moving to real exploitation.

## 25. Void (Pwn, 975 points)

`vuln` read 200 bytes into a 64-byte stack buffer. The binary had no canary, no PIE, and only one imported function, `read`. With no output function and no libc leak, the exploit was blind.

I used a two-stage chain. Stage A overflowed the saved RBP to a writable `.bss` address and used `__libc_csu_init` gadgets to call `read(0, stage, stage_len)`, then `leave; ret` pivoted the stack there. Stage B used ret2dlresolve to resolve `open`, `read`, and `write` by name. The first stage had to leave roughly a page of writable stack below the resolver frame, so the pivot target was near the top of the `.bss` page. The resolved `open("flag.txt")` returned descriptor 5 on the server; `read(5, buf, 0x60)` and `write(1, buf, 0x60)` sent the flag before the process crashed.

**Defensive lesson:** bound reads to buffer size, enable a canary and PIE, and prefer full RELRO so GOT-based resolver techniques fail.

## 26. Phreaky (Forensics, 975 points)

The capture contained ordinary DNS and HTTP noise plus SMTP traffic on port 25. Fifteen messages from `caleb@thephreaks.com` each carried a password in the text body and a password-protected zip attachment. The attachment names were split across RFC 2231 `filename*0` and `filename*1` headers.

I reassembled the SMTP streams in TCP sequence order, parsed each MIME message, read the password, and extracted `phreaks_plan.pdf.part1` through `part15`. Joining the parts produced a valid PDF whose FlateDecode streams contained the flag.

**Defensive lesson:** encrypted attachments with passwords in the same message provide little confidentiality, and splitting one file across many emails is a detectable exfiltration pattern.

## 27. LootStash (Reversing, 950 points)

The `stash` binary printed one random item from a table of 255 loot strings. The flag was one of those entries, but the program seeded `rand()` with time and only printed it roughly once in 255 runs.

Disassembly showed the table at vaddr `0x7060` was an array of pointers filled by `R_X86_64_RELATIVE` relocations. A plain file dump showed zeros, so I parsed `.rela.dyn`, collected the 255 addends, dereferenced each into `.rodata`, and printed the entry beginning with `HTB{`.

**Defensive lesson:** do not hide secrets in tables that ship with the client. Relocations or static analysis will reveal them without executing the program.

## 28. Regularity (Pwn, 975 points)

The service asked how I was doing and never terminated input on a newline. A register-jumping ROP chain reused existing gadgets to execute shellcode embedded in the input, recovering the flag.

## 29. Abyss (Pwn, 975 points)

A missing NUL terminator let a short read leak adjacent stack data. The exploit used the unterminated buffer to pull a libc address from the stack, computed the base, and invoked a one-gadget.

## 30. Labyrinth (Pwn, 975 points)

The service offered a hundred doors and allowed a change after displaying a hint. Selecting door 100, then declining the change, escaped the maze and printed the flag.

## 31. Router Web (Pwn, 975 points)

A firmware web panel exposed configuration endpoints. Abusing a use-after-free in device/config handling overwrote a vtable pointer, triggered `enable_dev_mode`, and reached a command-injection ping endpoint that read the flag.

## 32. NotADemocraticElection (Blockchain, 975 points)

The info server disclosed a private key and target contract. The attack deposited collateral and voted as every split of `SatoshiNakamoto`, exploiting an abusable hash comparison to win the election. Transactions were sent over JSON-RPC with `eth_account` after Foundry's `cast` was unavailable.

## Handling

Flags were saved only in local workspace files and submitted through the CTF platform. No flag value appears in this writeup.
