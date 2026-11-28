# Security Assessment Report: Host "DoubleTake"

**Classification:** Confidential: Internal Distribution Only
**Assessment type:** Authorized infrastructure penetration test (lab simulation)
**Target:** HTB DoubleTake, Easy Linux · **Date:** 27 November 2026
**Audience:** Executive stakeholders, IT Operations, Security Engineering

## 1. Executive Summary

The host was fully compromised from an unauthenticated position. Three distinct control failures chained together: an authentication bypass in the SSH stack, weak handling of saved browser credentials, and a privileged Docker daemon exposed through an application deploy feature. The result was a root shell on the host operating system, outside the container boundary.

**Overall risk: CRITICAL.** The issues are configuration and patch-management failures, not exotic attacks.

## 2. Scope and Method

Single assigned lab host. Phases: service enumeration, authenticated application mapping, credential handling review, and controlled exploitation with proof-of-compromise capture. No other system was touched; no destructive or persistence activity was performed.

## 3. Findings

| ID | Finding | Severity | Impact |
|---|---|---|---|
| DT-01 | musl/OpenSSH password authentication bypass for `*` accounts (CVE-2026-123158) | Critical | Unauthenticated shell as a system account inside the container |
| DT-02 | Firefox saved credentials with `encType 0` (no primary password) | High | Valid web-app credentials recoverable from a readable profile |
| DT-03 | Password reuse between the web application and SSH | High | One disclosure becomes interactive system access |
| DT-04 | `/deploy` accepts an arbitrary absolute workspace path | Critical | Application can write anywhere inside the container |
| DT-05 | Docker 29.5.0 resolves decompression helpers from the container overlay (CVE-2026-41567) | Critical | Arbitrary code execution as host root |

## 4. Attack Path

SSH bypass -> container shell -> saved credentials -> SSH as `bob` -> authenticated `/status` and `/deploy` -> overwrite container `xz` -> trigger `.tar.xz` decompression -> daemon executes trojan as host root -> root proof file captured.

## 5. Remediation Plan

| Priority | Action | Owner | Timeframe |
|---|---|---|---|
| P0 | Patch OpenSSH/musl; lock accounts explicitly; key-only SSH; disable password auth for service accounts | Infrastructure | 24-48h |
| P0 | Patch Docker; remove direct daemon API exposure from the app; run rootless where possible | Platform Engineering | 24-48h |
| P1 | Constrain deploy extraction to a fixed workspace; reject absolute paths and system destinations | Application Owner | 1 week |
| P1 | Remove browser-stored logins from hosts; enforce a primary password; move secrets to a manager | IT Operations | 1-2 weeks |
| P1 | Rotate reused credentials; enforce uniqueness and MFA | Identity | 1-2 weeks |
| P2 | Alert on long-password SSH attempts, system-account logins, deploy-to-`/`, daemon-spawned shells | Security Operations | 30 days |

## 6. Positive Observations

Minimal exposed port surface; application required authentication; containerisation existed. These did not compensate for the authentication flaw and the privileged-daemon exposure.

## 7. Conclusion

A container boundary does not contain a privileged daemon that executes attacker-influenced helpers. Patch management, explicit account locking, secret hygiene and strict deploy-path validation are the critical controls. Sensitive values are withheld from this report; proof was submitted through the authorized lab interface.
