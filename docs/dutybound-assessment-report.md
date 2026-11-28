# Security Assessment Report: Host "DutyBound"

**Classification:** Confidential: Internal Distribution Only
**Type:** Authorized lab penetration test (Medium Linux) · **Date:** 27 November 2026
**Target:** HTB DutyBound (`airsnacks.htb`) · **Audience:** Stakeholders, IT Ops, Security Engineering

## Executive Summary

A kiosk web application was compromised from an unauthenticated position and escalated to full host root control. Four independent control failures chained together: a boarding-pass parser that passed attacker-controlled text into a SQL statement, a database role with program-execution privilege, an X11 session that accepted input from a service account, and a root service that evaluated a group-writable CSV. Overall risk: **CRITICAL**.

## Findings

| ID | Finding | Severity | Remediation |
|---|---|---|---|
| DB-01 | SQL injection via BCBP airline-use field | Critical | Use parameterized queries; validate every parsed field |
| DB-02 | App DB role holds `pg_execute_server_program` | Critical | Revoke; use least-privilege roles; audit grants |
| DB-03 | `COPY TO PROGRAM` gave OS command execution as postgres | Critical | Remove program execution from app role; monitor daemon child processes |
| DB-04 | X11 display `:0` writable by service accounts | High | Isolate sessions; disable XTEST for untrusted users; use separate display per user |
| DB-05 | Root systemd unit `eval`s group-writable CSV | Critical | Root-own input files; strict parsing instead of eval; run service unprivileged |

## Attack Path

Cart session -> valid BCBP -> airline-use SQLi -> stacked query -> COPY TO PROGRAM -> postgres reverse shell -> X11 Ctrl+Alt+T -> kiosk user shell -> group-writable duty-rates CSV -> root SUID bash -> root proof file.

## Prioritized Actions

P0 (24-48h): patch SQL construction; revoke DB program-execution role; root-own the CSV and remove the eval.
P1 (1-2 weeks): isolate X11 sessions; audit service account privileges; deploy detection for daemon-spawned shells and unexpected SUID files.
P2 (30 days): regression tests for BCBP parsing, database grant reviews, systemd service hardening review.

## Positive Observations

Minimal port surface; TLS enforced; application-level eligibility checks present. These did not compensate for the unsafe SQL construction and over-privileged dependent services.

## Sensitive Data

Credentials and flags are withheld; proof was submitted through the authorized lab interface.
