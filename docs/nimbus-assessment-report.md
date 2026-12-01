# Nimbus: Security Assessment Report

**Classification:** Confidential, Internal Distribution Only
**Type:** Authorized lab penetration test, Hard Linux
**Date:** 1 December 2026
**Target:** HTB Nimbus, `nimbus.htb`, `aws.nimbus.htb`, emulator at `floci:4566`
**Audience:** Stakeholders, IT Operations, Security Engineering, Platform teams

## Executive Summary

An unauthenticated user could make the job scheduling application fetch any URL they supplied. The allowlist for that feature was a file extension check and a literal block on the metadata address, both trivially bypassed. The fetch reached the instance metadata service and returned temporary credentials for a role that could write to one job queue. A worker consumed that queue and deserialized messages with an unsafe YAML loader, so a message became code execution inside the worker container, which is where the first flag lived.

The second flag did not require a Linux kernel flaw. The AWS emulator behind the application accepted unauthenticated control-plane calls from the workload network. That allowed a privileged CodeBuild container to be created. The container image dropped privileges at startup, but the drop decision depended on a shell command that an environment variable could redefine, so the container kept root. From there, an overlay write plus a `core_pattern` change made the host kernel execute attacker code as root.

Overall risk: **CRITICAL**. Six independent control failures chained into full host compromise.

## Findings

| ID | Finding | Severity | Remediation |
|---|---|---|---|
| NB-01 | Server-side URL fetch validated by string comparison and file extension only | Critical | Parse the URL, resolve it, and validate the resolved address against an allowlist; reject all encodings of link-local, loopback and RFC1918 ranges; re-check after redirects |
| NB-02 | Instance metadata reachable from the web tier with a usable role | High | Require IMDSv2 with hop limit 1, or remove the role from the web tier entirely |
| NB-03 | Job submission role can write arbitrary messages to the worker queue | High | Scope to the exact queue and action required; validate message schema at the boundary |
| NB-04 | Worker deserializes queue bodies with `yaml.load` | Critical | Use `yaml.safe_load` and validate against a schema before execution; never execute content from a queue |
| NB-05 | Emulator control plane reachable from workloads without authentication | Critical | Segment the emulator network, require credentials for every service, and treat dev infrastructure as production for access control |
| NB-06 | Privileged CodeBuild containers, and a privilege drop decided by a `PATH`-resolved command | Critical | Disable privileged mode, drop capabilities, mount `/proc/sys` read only, and perform privilege decisions with absolute paths in a non-shell runtime |
| NB-07 | `/proc/sys/kernel/core_pattern` writable from a privileged container | Critical | Restrict privileged containers; monitor and alert on `core_pattern` changes; run with seccomp profiles that block the write |

## Attack Path

Unauthenticated request to the job preview, URL validation bypass with an encoded metadata address and a query string suffix, metadata credential theft, SQS enumeration, malicious queue message, unsafe YAML deserialization in the worker, worker container shell and first flag, unauthenticated emulator control plane, privileged CodeBuild project, environment based privilege drop bypass, overlay upper directory write, `core_pattern` modification, host kernel executes attacker script as root.

## Positive Observations

- Only two ports were exposed externally, and both ran current builds.
- The web preview used `safe_load`, which correctly prevented code execution at submission time. The failure was that the worker did not.
- The metadata role was tightly scoped to a single queue and action, which inside the emulator limited what the stolen credentials could do.

These controls did not compensate for the string based URL filter, the unauthenticated control plane, the unsafe deserialization, or the privileged build environment.

## Prioritized Actions

**P0, 24 to 48 hours:** replace the URL filter with resolved-address validation, move the worker to `safe_load` with schema validation, and disable privileged mode on build projects.

**P1, 1 to 2 weeks:** require authentication on the emulator control plane and segment it from workload networks, add IMDSv2 with a hop limit of one, and rotate the metadata role.

**P2, 30 days:** add regression tests for encoded IP forms in every URL fetcher, alert on `core_pattern` and `modprobe` path changes across the fleet, and audit build images for privilege drops that shell out to `PATH` resolved binaries.

## Sensitive Data

Credentials, tokens and flags are withheld. Proof was submitted through the authorized lab interface and stored only in a local workspace file.

## Conclusion

The target was compromised from an unauthenticated position to root on the host. No single step required a memory corruption exploit. The chain worked because each layer trusted the layer before it: the fetcher trusted a string, the metadata service trusted the web tier, the queue trusted its producer, the worker trusted its messages, and the build platform trusted an environment variable.