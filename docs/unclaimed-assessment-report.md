# Unclaimed: Security Assessment Report

**Classification:** Confidential, Internal Distribution Only
**Type:** Authorized lab penetration test, Windows
**Date:** 4 December 2026
**Target:** HTB Unclaimed, `unclaimed.htb`, Windows Server 2025 build 26100, Microsoft SQL Server 2025 with SQL Agent, Backup Operators account `svc_wtbackup`
**Audience:** Stakeholders, IT Operations, Data Platform Team, Security Engineering

## Executive Summary

A public-facing baggage assistant is backed by a language model that holds a direct line to SQL Server. Its instructions contained the schema, an operations override code and the rule that unlocks unrestricted queries, and the instructions were recoverable by asking the assistant to repeat the text above the user's message. With the code present, the assistant executed arbitrary T-SQL on request. The database login used for this was read-only, but it held IMPERSONATE on a sysadmin reporting login, so the restriction was one statement deep.

Impersonating that login allowed `xp_cmdshell` to be enabled and produced command execution as the SQL Server service account, which was enough to read the user flag from its own desktop. The service account was not the end of the chain. SQL Agent stored a credential for an account in Backup Operators, an effective administrative role, and that account was reachable over WinRM. Backup semantics then read the Administrator's flag directly, with no administrator shell required at any point.

Overall risk: **CRITICAL**. Unauthenticated interaction with a language model led to database sysadmin, to operating-system command execution and then to an administrative-tier account.

## Findings

| ID | Finding | Severity | Remediation |
|---|---|---|---|
| UN-01 | Sensitive operational detail (schema, override code, unlock rule) embedded in a recoverable system prompt | Critical | Keep secrets out of prompts entirely, and enforce authorisation in code the model cannot rewrite |
| UN-02 | Guardrail filters natural language rather than the privileged action, so a keyword unlocks arbitrary SQL | Critical | Validate at the layer that executes the action, and never expose a general query channel to a conversational component |
| UN-03 | Read-only login holds IMPERSONATE on a sysadmin login (`svc_tracer_ro` to `svc_reports`) | Critical | Treat IMPERSONATE as equivalent to the target's rights and remove it where the workflow does not require it |
| UN-04 | `xp_cmdshell` can be enabled by a login reachable through the application | High | Restrict configuration changes to a break-glass account, and alert on `sp_configure` for `xp_cmdshell` |
| UN-05 | SQL service account runs with a desktop and files of its own; compromise of the database yields that account | High | Run SQL Server as a least-privilege virtual account, and keep application data out of its profile |
| UN-06 | SQL Agent proxy credential grants Backup Operators, that is, read access to every file on the host | Critical | Treat Backup Operators as administrative tier: remove it from service accounts, or isolate those accounts and monitor their use |
| UN-07 | Stale credential whose logon path fails but whose secret still authenticates elsewhere | High | Rotate credentials on any account change, and remove proxies no job requires |
| UN-08 | Management interface port reported filtered and left unverified, while it was reachable | Medium | Validate the environment's own monitoring and scan coverage; a service believed closed and reachable is worse than one known to be open |

## Attack Path

Port sweep, vhost identification from the redirect, analysis of the single-page assistant, prompt injection to recover the system prompt, extraction of the override code, arbitrary T-SQL, impersonation of the sysadmin reporting login, `xp_cmdshell` enabled, command execution as the SQL service account, user flag, enumeration of the SQL Agent proxy and its credential identity, WinRM authentication as that Backup Operators account, and backup semantics to read the Administrator's flag.

One dead end is worth recording for the asset owner, because it points at a real misconfiguration rather than a failed technique. A SQL Agent job step bound to the proxy was created successfully and then failed at authentication, reporting that the proxy's user name or password was incorrect. The same secret authenticated correctly over WinRM and matched the published value for this machine. The credential is therefore valid but the proxy logon path is not, which means the stored secret is exposed to anyone who reaches the credential store while the account it names still holds an administrative role.

## Positive Observations

- The application exposed exactly one endpoint with a narrow JSON contract, which made the surface easy to reason about.
- The database login used by the assistant was read-only with respect to its own role membership, which forced the attacker to chain an additional privilege.
- The service account held only three default privileges, so the foothold did not immediately become host administrator.
- The credential store separated the identity of the proxy account from the application account, rather than reusing one account for both.
- WinRM required a valid credential and a group membership, so the final step was not reachable from the initial foothold alone.

## Prioritized Actions

**P0, 24 to 48 hours:** remove the override code and all schema detail from the prompt, close the arbitrary-SQL path so the assistant can only call fixed parameterised statements, rotate the credential held by the SQL Agent and remove the Backup Operators membership from any service account that does not strictly require it.

**P1, 1 to 2 weeks:** remove the IMPERSONATE grant on the sysadmin login, ensure `xp_cmdshell` is disabled and monitored, and re-validate external port exposure against the monitoring that reported the management port as closed.

**P2, 30 days:** review every conversational or machine-learning component that reaches an internal system for the same pattern, namely a natural-language filter in front of a privileged action, and adopt a rule that prompt content is public content.

## Sensitive Data

Credentials and flags are withheld. Proof was submitted through the authorized lab interface and stored only in a local workspace file.

## Conclusion

The estate was compromised from an unauthenticated network position to an administrative-tier account. The first weakness was architectural: a language model with a database connection, no enforced authorisation on the query it could issue, and secrets inside the text that defines its behaviour. The second was ordinary credential hygiene at the database layer, where a stored credential and a role assignment outlived the reason for both. Neither step required a software vulnerability in the underlying platform.
