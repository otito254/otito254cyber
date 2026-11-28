# Security Assessment Report: Host "Stream"

**Classification:** Confidential, Internal Distribution Only
**Type:** Authorized lab penetration test, Medium Linux
**Date:** 27 November 2026
**Target:** HTB Stream, `api.htb-airport.htb` and `db.htb-airport.htb`
**Audience:** Stakeholders, IT Operations, Security Engineering

## Executive Summary

An unauthenticated observer could reach a Spring Boot management endpoint that exposed a JVM heapdump. Secrets recovered from that dump granted access to an internal ClickHouse service. An XML parser in the AIDX ingestion pipeline allowed external entity resolution, turning a data-ingest feature into an arbitrary local file read. A credential in the Kafka broker configuration was reused for system SSH access. Finally, a root systemd timer executed a Python formatter from a directory writable by the ClickHouse service. Overwriting that formatter produced root code execution.

Overall risk: **CRITICAL**. Four independent control failures chained into full host compromise.

## Findings

| ID | Finding | Severity | Remediation |
|---|---|---|---|
| ST-01 | Spring Boot Actuator `heapdump` exposed without authentication | Critical | Restrict Actuator to `health,info`; bind management endpoint to localhost; require authentication; block `heapdump` at the reverse proxy |
| ST-02 | ClickHouse service credential recoverable from heap memory | High | Avoid long-lived plaintext credentials; use secret management and rotation; reduce heap lifetime of secrets |
| ST-03 | XXE via `lxml` with DTD and entity resolution enabled | Critical | Disable DTD loading and entity resolution; use `defusedxml`; reject `DOCTYPE` in untrusted XML |
| ST-04 | Parsed XHTML stored verbatim, exposing resolved file content | High | Restrict stored fields to an allowlist of expected elements; strip unknown text nodes |
| ST-05 | Kafka SASL credential stored in plaintext configuration and reused for SSH | Critical | Use a secrets manager or SCRAM/mTLS; forbid credential reuse between services; rotate exposed credentials |
| ST-06 | Secret passed as a command-line argument to `clickhouse-client` | High | Use a permission-restricted file, environment variable, or stdin; never place secrets in `argv` |
| ST-07 | ClickHouse `default` account has `FILE` privilege | High | Remove or restrict `default`; grant `FILE` only to specific accounts; keep `user_files` read-only for untrusted services |
| ST-08 | Root timer executes a formatter from a ClickHouse-writable directory | Critical | Move the formatter to a root-owned path; run the drainer under an unprivileged account with `NoNewPrivileges` and `ProtectSystem` |

## Attack Path

Unauthenticated HTTP request to Actuator heapdump, secret recovery, ClickHouse access, AIDX insert with external entity, file read from the parser, Kafka credential recovery, SSH as service user, local timer enumeration, short-lived process argument capture, ClickHouse `FILE` write, formatter overwrite, DLQ trigger, root execution.

## Positive Observations

- Only two ports were exposed externally, and SSH used a current OpenSSH build.
- The ingestion service did not parse XML itself, which limited the initial attack surface.
- The malicious record was isolated in a quarantine path rather than silently dropped.

These controls did not compensate for the unauthenticated heapdump, unsafe XML parser, credential reuse, and root-owned execution of a writable script.

## Prioritized Actions

**P0, 24 to 48 hours:** disable heapdump exposure, patch the XML parser, revoke and rotate the reused service credential, move the formatter to a root-owned path.

**P1, 1 to 2 weeks:** remove secrets from process arguments, restrict ClickHouse `FILE` grants, isolate the DLQ drainer under a dedicated unprivileged service account.

**P2, 30 days:** regression tests for XML external entities, scheduled review of systemd units that execute interpreted files, and a service-credential reuse audit.

## Sensitive Data

Credentials and flags are withheld. Proof was submitted through the authorized lab interface and stored only in a local workspace file.

## Conclusion

The box was compromised from an unauthenticated position to full root control. The decisive weakness was not a single missing patch but a chain of trust boundaries that each assumed the previous layer had already validated its input.
