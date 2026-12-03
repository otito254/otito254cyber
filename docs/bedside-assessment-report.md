# Bedside: Security Assessment Report

**Classification:** Confidential, Internal Distribution Only
**Type:** Authorized lab penetration test, Medium Linux
**Date:** 3 December 2026
**Target:** HTB Bedside, `bedside.htb`, `research.bedside.htb`, internal image viewer on port 3000
**Audience:** Stakeholders, Clinical IT, Data Engineering, Security Engineering

## Executive Summary

A public research portal accepted medical files from anyone, without authentication, and converted them on the server. The conversion library was a version of `pdfminer.six` that deserialises CMap resources from PDF documents, so an uploaded PDF could name a file the attacker had also uploaded and have its contents executed. That produced a shell inside the PDF worker container within thirty seconds.

The container was not the objective. It shared a writable data volume with the host, and it could reach a development image viewer that listened only on the host's Docker gateway. That viewer resolved paths outside its root, which exposed one user's private SSH key. With the key, the host account offered a single sudo right: a training script that loads the newest machine learning checkpoint from the same shared volume with pickle deserialisation enabled.

Because the container could write to that volume and the script ran as root, the container's write access was effectively root access. A crafted checkpoint produced a root shell.

Overall risk: **CRITICAL**. Four independent control failures, two of them known CVEs (CVE-2025-64512 and CVE-2025-58756), chained from unauthenticated upload to root.

## Findings

| ID | Finding | Severity | Remediation |
|---|---|---|---|
| BD-01 | Unauthenticated upload endpoint that parses attacker-supplied documents server side | Critical | Require authentication, enforce content type and size, and process uploads in an isolated, network-denied sandbox |
| BD-02 | `pdfminer.six` version vulnerable to CVE-2025-64512 (unsafe CMap pickle deserialisation) | Critical | Pin and patch the library, and treat any parser that deserialises input as remote code execution until proven otherwise |
| BD-03 | PDF conversion runs in a worker that shares a writable volume with the host | High | Give the converter no shared writable mounts, and no route to host services |
| BD-04 | Internal development server reachable from the container and vulnerable to path traversal | Critical | Do not expose development servers to container networks; normalise and allowlist paths; run as a user with no access to secrets |
| BD-05 | SSH private key world readable in a user home directory reachable by the traversal | High | Keys at `0600`, passphrase protected, and never stored where an unrelated service account can read them |
| BD-06 | Root-owned trainer loads model checkpoints with `torch.load(..., weights_only=False)` | Critical | Use `weights_only=True`, verify artefact signatures, and load only from a root-owned path |
| BD-07 | Shared data volume lets an unprivileged container write the input to a root process | Critical | Separate volumes by trust level; a container must not be able to influence root execution paths |
| BD-08 | `NOPASSWD` sudo on a script that reads attacker-writable data | High | Scope sudo to fixed arguments, and audit every path the script reads |

## Attack Path

Anonymous upload to the research portal, pickle and PDF written to the uploads directory, PDF conversion by the `pdfminer.six` worker, CMap deserialisation, shell as the container user, discovery of the host gateway service on port 3000, path traversal to `/etc/passwd` and the developer SSH key, SSH to the host, `user.txt`, inspection of the sudo rule, malicious checkpoint placed in the shared volume from the container, trainer executed under sudo as root, SUID shell, `root.txt`.

## Positive Observations

- The container ran without capabilities, without a Docker socket, and as a non-root user, which limited what the first shell could do directly.
- The internal image viewer was bound to the host gateway rather than the external interface, so it was not reachable from the internet.
- The host account had exactly one sudo right, and the trainer's behaviour is deterministic and readable.
- The main clinic site exposed no application logic at all, which removed an entire class of web findings.

These controls shaped the path but did not stop it: the shared volume and the parse-then-deserialise pattern crossed both boundaries.

## Prioritized Actions

**P0, 24 to 48 hours:** patch `pdfminer.six`, move PDF conversion into a sandbox with no shared mounts and no host route, and change the trainer to `weights_only=True`.

**P1, 1 to 2 weeks:** remove the development server from the container network, fix the traversal and allowlist served paths, restrict key permissions, and move the checkpoint directory to a root-owned path outside any container mount.

**P2, 30 days:** inventory every service that deserialises a file format (PDF, pickle, model, archive), add signature verification for model artefacts, and test that no container can write to a path a root process reads.

## Sensitive Data

The recovered private key, credentials and flags are withheld. Proof was submitted through the authorized lab interface and stored only in a local workspace file.

## Conclusion

The target was compromised from an unauthenticated position to root. Two of the four steps were unsafe deserialisation of a document a user supplied, once at the parser and once at the model loader. The other two were boundary failures: a container that could read host files through a development service, and a container that could write data a root process would execute. Neither required an exploit beyond the published CVE behaviour.