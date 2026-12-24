# Assistant :  RUNBOOK.md
# HTB Sherlock :  Assistant (DFIR)

## Source
Research note reconstructed from public HTB metadata :  no local solution artifacts on disk. The official HTB writeup is **locked** (encrypted per platform guidelines, available to recruiters on request; writeup locked until Sherlock retirement).
Category: DFIR · Difficulty: Very Easy · Rating 4.4★ (71 votes) · 1422 points · 19 Nov 2026

## Challenge type
catgrep-style DFIR investigation :  players examine supplied forensic evidence and answer guided questions.

## Publicly known facts
- Name: Assistant
- Category: DFIR
- Difficulty: Very Easy
- HTB URL: https://app.hackthebox.com/sherlocks/Assistant
- Writeup status: locked on inksec.io ("encrypted per platform guidelines · password available to recruiters on request")

## Approach (generic catgrep DFIR)
When the evidence archive becomes available:
1. Download the Sherlock ZIP (password: `hackthebox` unless HTB states otherwise).
2. Identify the evidence type (logs, PCAP, registry hives, memory dump, file-system artifacts).
3. Run appropriate DFIR tools: strings/grep for catgrep-style evidence, Zimmerman tools (MFTECmd, ECmd, JLECmd) for registry, Hayabusa/Chainsaw for event logs, Volatility for memory.
4. Answer each guided question from the evidence, recording the exact command/query and evidence source.

## Limitation
No writeup, flag, or task answers exist locally or publicly (writeup locked by HTB). This RUNBOOK is a placeholder pending local evidence acquisition.
