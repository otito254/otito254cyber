# Offensive Security Lab Portfolio

A static, dependency-free portfolio for documenting authorized Hack The Box practice. Colour and type tokens are inlined in `assets/css/styles.css`, so there is no build step and no dependency outside this repository.

## Public presence

- Portfolio site: https://otito254cyber.vercel.app/
- Portfolio repository: https://github.com/otito254/otito254cyber
- GitHub profile repo: https://github.com/otito254/otito254

The deployed site and the profile README can lag this repository. `docs/public-presence.md` records what each location holds, the published counters, and the sync steps.

## Structure

```
index.html                     Landing page
case-studies/cap.html           Cap case study
case-studies/doubletake.html    DoubleTake case study
assets/css/styles.css           Styles and inlined design tokens
assets/js/main.js               Mobile nav + reduced-motion-aware reveal
docs/cap-writeup.md             Sanitized technical writeup (credentials redacted)
docs/cap-poc.py                 End-to-end reproduction script (no hardcoded secrets)
docs/cap-assessment-report.md   Stakeholder-style report
docs/doubletake-writeup.md      Sanitized technical writeup (credentials redacted)
docs/doubletake-poc.py          End-to-end reproduction script (no hardcoded secrets)
docs/doubletake-assessment-report.md  Stakeholder-style report
case-studies/dutybound.html     DutyBound case study
docs/dutybound-writeup.md       Sanitized technical writeup
docs/dutybound-poc.md           Proof of concept (Markdown)
docs/dutybound-assessment-report.md  Stakeholder-style report
case-studies/layover.html       Layover case study
docs/layover-writeup.md         Sanitized technical writeup
docs/layover-poc.md             Proof of concept (Markdown)
docs/layover-assessment-report.md  Stakeholder-style report
case-studies/stream.html        Stream case study
docs/stream-writeup.md          Sanitized technical writeup
docs/stream-poc.md              Proof of concept (Markdown)
docs/stream-assessment-report.md  Stakeholder-style report
case-studies/two-million.html     TwoMillion case study
docs/two-million-writeup.md       Sanitized technical writeup
docs/two-million-poc.md           Proof of concept (Markdown)
docs/two-million-assessment-report.md  Stakeholder-style report
case-studies/touch.html           Touch case study
docs/touch-writeup.md             Sanitized technical writeup
docs/touch-poc.md                 Proof of concept (Markdown)
docs/touch-assessment-report.md   Stakeholder-style report
case-studies/management.html      Management case study
docs/management-writeup.md        Sanitized technical writeup
docs/management-poc.md            Proof of concept (Markdown)
docs/management-assessment-report.md  Stakeholder-style report
case-studies/ctf-try-out-1434.html  CTF arena case study
docs/ctf-try-out-1434-writeup.md  Sanitized CTF technical writeup
docs/ctf-try-out-1434-poc.md     CTF proof of concept
docs/ctf-try-out-1434-report.md  CTF engagement report
case-studies/nimbus.html         Nimbus case study
docs/nimbus-writeup.md           Sanitized technical writeup
docs/nimbus-poc.py               End-to-end reproduction script
docs/nimbus-assessment-report.md Stakeholder-style report
case-studies/pingpong.html        PingPong case study
docs/pingpong-writeup.md          Sanitized technical writeup
docs/pingpong-poc.py              End-to-end reproduction script
docs/pingpong-assessment-report.md Stakeholder-style report
case-studies/bedside.html         Bedside case study
docs/bedside-writeup.md           Sanitized technical writeup
docs/bedside-poc.py               End-to-end reproduction script
docs/bedside-assessment-report.md Stakeholder-style report
case-studies/paperwork.html       Paperwork case study
docs/paperwork-writeup.md         Sanitized technical writeup
docs/paperwork-poc.py             End-to-end reproduction script
docs/paperwork-assessment-report.md Stakeholder-style report
case-studies/enigma.html          Enigma case study
docs/enigma-writeup.md            Sanitized technical writeup
docs/enigma-poc.py                End-to-end reproduction script
docs/enigma-assessment-report.md  Stakeholder-style report
case-studies/connected.html       Connected case study
docs/connected-writeup.md         Sanitized technical writeup
docs/connected-poc.py             End-to-end reproduction script
docs/connected-assessment-report.md Stakeholder-style report
case-studies/unclaimed.html       Unclaimed case study
docs/unclaimed-writeup.md         Sanitized technical writeup
docs/unclaimed-poc.py             End-to-end reproduction script
docs/unclaimed-assessment-report.md Stakeholder-style report
case-studies/darkzeroreturns.html  DarkZeroReturns case study
docs/darkzeroreturns-writeup.md    Sanitized technical writeup
docs/darkzeroreturns-poc.py        End-to-end reproduction script
docs/darkzeroreturns-assessment-report.md Stakeholder-style report
case-studies/spindle.html         Spindle case study
docs/spindle-writeup.md           Sanitized technical writeup
docs/spindle-poc.py               End-to-end reproduction script
docs/spindle-assessment-report.md Stakeholder-style report
case-studies/autopilot.html       Autopilot case study
docs/autopilot-writeup.md         Sanitized technical writeup
docs/autopilot-poc.py             End-to-end reproduction script
docs/autopilot-assessment-report.md Stakeholder-style report
case-studies/scaffold.html        Scaffold case study
docs/scaffold-writeup.md          Sanitized technical writeup
docs/scaffold-poc.py              End-to-end reproduction script
docs/scaffold-assessment-report.md Stakeholder-style report
case-studies/akerva.html          Akerva Fortress case study (separate track, eight flags)
docs/akerva-writeup.md            Sanitized public writeup
docs/akerva-poc.py                Full-chain reproduction script (password derived at runtime)
docs/akerva-sudo-exploit.c        Static CVE-2019-18634 proof of concept
docs/akerva-console.py            Werkzeug debug console driver
docs/akerva-assessment-report.md  Stakeholder-style report
docs/akerva-technical-report.md   Technical assessment report with OWASP, ATT&CK and CIS mappings
docs/akerva-runbook.md            Reproduction runbook and troubleshooting index
case-studies/xo-xo-exploit.html   XO XO Exploit case study (single web challenge, separate track)
docs/xo-xo-exploit-writeup.md     Sanitized technical writeup (flag values redacted)
docs/xo-xo-exploit-poc.py         End-to-end reproduction script
case-studies/spookypass.html      SpookyPass case study (single reversing challenge, separate track)
docs/spookypass-writeup.md        Sanitized technical writeup (password and flag redacted)
docs/spookypass-poc.py            Static ELF flag extractor (no hardcoded flag)
case-studies/true-length.html     True Length case study (single pwn challenge, separate track)
docs/true-length-writeup.md       Sanitized technical writeup (flag and target redacted)
docs/true-length-poc.py           Remote exploit (host/port required, no hardcoded target)
case-studies/dark-embergo.html    Dark Embargo case study (single web challenge, separate track)
docs/dark-embergo-writeup.md      Sanitized technical writeup (flag and target redacted)
docs/dark-embergo-poc.py          Remote php2shell exploit (URL/command required, no hardcoded target)
case-studies/groundcontrol.html   GroundControl case study (single hardware challenge, separate track)
docs/groundcontrol-writeup.md     Sanitized technical writeup (flag and target redacted)
docs/groundcontrol-poc.py         MAVLink pcap/live replay (endpoint/pcap required, no hardcoded target or flag)
marketing/README.md             Draft index and posting rules (directory is gitignored)
marketing/layover-*.md          Layover posts and resume lines
marketing/stream-*.md           Stream posts and resume lines
marketing/nimbus-*.md           Nimbus drafts, held until the case study publishes
career/linkedin-profile.md      LinkedIn headline, About draft, skills and keywords
docs/public-presence.md         Canonical URLs, published status, sync checklist
DESIGN.md                       Antislop direction and decision log
```

## Preview locally

```bash
cd /home/scop/Documents/htb-portfolio
python3 -m http.server 8000
# open http://localhost:8000
```

## CTF arena track

The CTF Try Out 1434 artifacts are a separate track from the machine portfolio. They record thirty-eight solved scenarios: 35825 points, rank 1, 38 of 38 flags. Machine counters do not include CTF flags.

## Fortress track

Akerva is an HTB Fortress, so it is tracked separately as well: eight standalone flags rather than a user and root pair, recorded in `case-studies/akerva.html` and the `docs/akerva-*` files. The machine counter stays at nineteen and the flag counter at thirty-eight, because a Fortress is not a machine and its flags are not machine proofs. The status panel carries the fortress result on its own row.

## Web challenges track

XO XO Exploit and Dark Embargo are web challenges, not machines, so they have their own case study and status row: two flags, no user/root pair, and no machine or flag-counter bump. XO XO Exploit is a Very Easy XXE challenge where a validation loop skipped the next song after a splice; Dark Embargo is a Medium PHP2Shell challenge where a static brochure is still processed by Apache mod_php, and CVE-2026-109618/109619 in `session.upload_progress` are chained through worker saturation, a 600 KB `Set-Cookie` leak, and a fake `HashTable` destructor calling `system()` as `www-data`. The case studies are `case-studies/xo-xo-exploit.html` and `case-studies/dark-embergo.html`, with sanitized writeups and reproduction scripts in `docs/xo-xo-exploit-*` and `docs/dark-embergo-*`. Public copies redact flag values and spawned target addresses.

## Reversing track

SpookyPass is a single Very Easy reversing challenge, not a machine, so it has its own case study and status row: one flag, no user/root pair, and no machine or flag-counter bump. The case study is `case-studies/spookypass.html`, with the sanitized writeup and static extractor in `docs/spookypass-writeup.md` and `docs/spookypass-poc.py`. Public copies redact the password and flag values; the PoC extracts the flag from the shipped binary when run.

## Pwn challenges track

True Length is a single Medium pwn challenge, not a machine, so it has its own case study and status row: one flag, no user/root pair, and no machine or flag-counter bump. The bug is a length mismatch: `recv(..., MSG_TRUNC)` reports the true packet length while storing only 256 bytes, the preview leaks PIE/libc pointers, and `normalize_packet` memcpy's 512 bytes into a 128-byte stack buffer. The case study is `case-studies/true-length.html`, with the sanitized writeup and remote exploit in `docs/true-length-writeup.md` and `docs/true-length-poc.py`. Public copies redact the flag value and the spawned target address; the PoC takes the target host and port as arguments and prints the target flag.

## Hardware challenges track

GroundControl is a single Medium Hardware challenge, not a machine, so it has its own case study and status row: one flag, no user/root pair, and no machine or flag-counter bump. The pcap of an earlier MAVLink operator session contains a `DO_REPOSITION` to a point 1 km at 300 degrees from a four-waypoint square. The live telemetry gives no waypoint, fence, or hint; replaying the command on the live drone reaches the cached objective, where a `STATUSTEXT` carries the flag. The case study is `case-studies/groundcontrol.html`, with the sanitized writeup and PoC in `docs/groundcontrol-writeup.md` and `docs/groundcontrol-poc.py`. Public copies redact the flag value, the spawned target address, and the captured STATUSTEXT output; the PoC takes the endpoint and optional pcap and prints a flag-like STATUSTEXT when run against the live vehicle.

## Misc challenges track

Phosphor Ghost is a single Medium Misc challenge, not a machine, so it has its own case study and status row: one flag, no user/root pair, and no machine or flag-counter bump. The 683-byte `PHOS` VRAM snapshot contains a 64-entry 8×8 glyph table and two index strings; the first decodes to `SIGNAL LOST`, and the second is XORed with `0x10` to a flag. The case study is `case-studies/phosphor-ghost.html`, with the sanitized writeup and PoC in `docs/phosphor-ghost-writeup.md` and `docs/phosphor-ghost-poc.py`. Public copies redact the flag value; the PoC contains no hardcoded flag and prints it when run against the artifact.

## Adding a new box

1. **Generate or confirm the design system** (new project only):

   ```bash
   python3 /home/scop/.hermes/skills/creative/ui-ux-pro-max/scripts/search.py \
     "cybersecurity portfolio dark technical minimal" --design-system \
     -p "HTB Portfolio" --persist --preview --tokens css \
     --output-dir /home/scop/Documents/htb-design-system
   ```

   For a page-specific override, add `--page <page-name>`; that file overrides `MASTER.md` for that page.

2. **Add a case study**: copy `case-studies/cap.html` to `case-studies/<box>.html`, replace the content, keep the structure (result to attack chain to findings to evidence to links).

3. **Add docs**: put the sanitized writeup, PoC and report in `docs/`. Redact all credentials, tokens and flag values in public copies.

4. **Update the landing page**: add a card in the `#work` grid and bump the counters in the status panel. For a non-machine challenge, add its own card and status row instead (see the CTF, Fortress, web, reversing and pwn tracks).

5. **Verify**: check every relative link, keyboard focus, 375/768/1024/1440 widths, and `prefers-reduced-motion`.

## Rules

- Authorized lab ranges only. No production or third-party systems.
- No secrets, flags or personal data in public files.
- Every claim in a case study must be backed by recorded evidence.
