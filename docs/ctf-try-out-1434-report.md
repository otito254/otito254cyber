# CTF Engagement Report: Try Out 1434

**Classification:** Internal, Portfolio Use  
**Event:** Hack The Box CTF Try Out 1434  
**Team:** xforge, 1 player  
**Format:** Jeopardy, 38 scenarios across 11 categories  
**Result:** 35825 points, 38 of 38 flags, rank 1

## Executive Summary

I joined the public try-out arena as a solo team and worked through thirty-eight scenarios spanning hardware, crypto, web, and misc categories. The approach favored challenges with verifiable local artifacts or deterministic service behavior. All thirty-eight flags were accepted.

The exercise reinforced that CTF scoring rewards breadth as much as depth. The thirty-eight solved scenarios cover eleven distinct primitive classes: hardcoded logic constants, hidden data in fabrication files, classical substitution, per-character oracle abuse, serial debug leakage, filtered template injection, supply chain poisoning, blind ret2dlresolve, SMTP stream reassembly, static relocation analysis, register-jump ROP, BLS rogue key attack, and EC-LCG state recovery.

## Scenario Summary

| Scenario | Category | Points | Primitive |
|---|---|---|---|
| Welcome to CTF | Warmup | 725 | Plaintext in HTTP response |
| It's Oops PM | Hardware | 850 | Hardcoded HDL comparison |
| Critical Flight | Hardware | 875 | Hidden text in Gerber layers |
| Dynastic | Crypto | 925 | Position-dependent Caesar cipher |
| Character | Misc | 950 | Per-character read oracle |
| Debug | Hardware | 925 | UART boot-log disclosure |
| Flag Command | Web | 925 | Hidden command in client-side API data |
| TimeKORP | Web | 925 | Shell command injection |
| Jailbreak | Web | 875 | XML external entity with reflected output |
| Stop Drop and Roll | Misc | 950 | Deterministic response oracle |
| Chrono Mind | Misc | 975 | Path traversal, prompt injection and code execution |
| Locked Away | Misc | 975 | Python jail substring bypass |
| Hidden Path | Misc | 975 | Invisible Unicode command injection |
| Guild | Web | 950 | Filtered Jinja SSTI to EXIF SSTI to admin reset |
| Labyrinth Linguist | Web | 950 | Apache Velocity SSTI to RCE |
| Uplinks | Web | 1000 | Sanitized Vue template injection to agent cookie theft |
| HTB Proxy | Web | 975 | DNS SSRF, request smuggling and shell injection |
| Blueprint Heist | Web | 975 | wkhtmltopdf file read, JWT forgery, SQLi to template RCE |
| OmniWatch | Web | 975 | Cache poisoning, XSS, LFI, JWT forgery, SQLi |
| Prison Pipeline | Misc | 975 | File read to credential theft to npm supply chain |
| Shush Protocol | ICS | 90 | Cleartext Modbus traffic analysis |
| Dynamic Paths | Coding | 950 | Dynamic programming over 100 grids |
| An unusual sighting | Forensics | 950 | SSH log and bash history correlation |
| Getting Started | Pwn | 975 | Guided stack buffer overflow to target overwrite |
| Void | Pwn | 975 | Blind ret2dlresolve with stack pivot and CSU gadgets |
| Phreaky | Forensics | 975 | SMTP stream reassembly and split PDF recovery |
| LootStash | Reversing | 950 | Static relocation table recovery |
| Regularity | Pwn | 975 | Register-jump ROP chain |
| Abyss | Pwn | 975 | Unterminated buffer leak to one-gadget |
| Labyrinth | Pwn | 975 | Door-choice logic bypass |
| Router Web | Pwn | 975 | UAF vptr overwrite and command injection |
| NotADemocraticElection | Blockchain | 975 | Vote hash collision by name splitting |
| Silicon Data Sleuthing | Forensics | 975 | SPI flash dump analysis with JFFS2 overlay and sysupgrade.tgz extraction |
| Blessed | Crypto | 975 | BLS rogue key attack + EC-LCG state recovery + universal ZKP forgery |

## Strengths Demonstrated

- Read and interpreted VHDL well enough to isolate a backdoor trigger.
- Built a small Gerber renderer to inspect non-obvious fabrication layers.
- Reversed a classical cipher from its implementation rather than guessing.
- Scripted a networked oracle reliably, including prompt interleaving.
- Used the official Saleae automation API to convert a proprietary capture into a clean UART log.

## Gaps and Next Steps

- Hardware tooling is a bottleneck. The Logic 2 automation workflow worked, but a repeatable harness should be saved for future captures.
- All scenarios solved. Full completion. Skew toward web, pwn, and reversing, which need more time per flag.
- A team of up to five players would allow parallel work and a much higher final rank.

## Recommendations for Future Runs

1. Triage all challenges by asset type and expected effort before spending time.
2. Keep a reusable toolchain for Gerber rendering, UART decoding, and service oracles.
3. Use a team to cover categories in parallel.
4. Record sanitized writeups after each solve, not at the end of the event.

## Artifact Handling

Flags are stored only in local workspace files and were submitted through the CTF platform. This report contains no flag values.
