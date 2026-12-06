# Spindle: Security Assessment Report

**Classification:** Confidential, Internal Distribution Only
**Type:** Authorized lab penetration test, Easy Linux, containerized application with a host model serving pipeline
**Date:** 6 December 2026
**Target:** HTB Spindle, edge host (`nginx` front end, flow builder container, model proxy, model loader)
**Audience:** Stakeholders, Platform Engineering, Application Security, Security Engineering

## Executive Summary

A language flow builder was deployed as delivered, which includes an auto login route that mints a superuser session to any caller. Nothing had to be compromised to reach the application's administrative surface: asking for a session was enough. From there, a supported feature that runs user supplied Python in the application process provided a shell in the container, and the container's environment handed over the credential the application uses for its model calls.

That credential reached the model proxy running on the same host. The proxy exposes a guardrail test endpoint that compiles and runs a caller's code behind a blacklist of source names. The blacklist was bypassed by reconstructing the blocked names at run time rather than spelling them in the source, which recovered the interpreter's own import machinery and executed commands as the proxy's service account. The first flag sits in that account's home. This is a published vulnerability (CVE-2026-40217), and the affected range ends in a release this deployment had not applied.

Root came from a design decision rather than a coding error. A model loader runs as root and reloads the model package whenever its manifest changes. The package directory is owned by the account that runs inference, which is the account the previous step had already obtained. Because the manifest may name a library to load, and that name is opened with the dynamic loader, a compiled file placed in the package executed as root before any validation of the file took place.

Overall risk: **CRITICAL**. Three control failures, two of them configuration decisions and one of them a boundary drawn in the wrong layer, chained from an unauthenticated request on the network to root on the host.

## Findings

| ID | Finding | Severity | Remediation |
|---|---|---|---|
| SP-01 | The flow builder answers an unauthenticated auto login request with a superuser session, so the administrative surface has no login step | Critical | Disable auto login, set an administrator password during deployment, and pin a release where the route does not mint sessions by default |
| SP-02 | The custom component feature executes arbitrary Python inside the application process, in the same container that holds the application's credentials | Critical | Treat flow authoring as code execution: restrict who may author flows, run them in a sandbox with a restricted namespace, and give the workspace no ambient credentials |
| SP-03 | The application's model key is readable from its own process environment and is accepted by the proxy for privileged endpoints | High | Deliver secrets at run time from a secret store, scope keys per workload, and ensure a container environment never carries a credential that unlocks more than that container's job |
| SP-04 | The proxy's guardrail test endpoint compiles attacker supplied code, and its source name blacklist is bypassed by rewriting bytecode at run time | Critical | Upgrade past the fixed release, remove the test endpoint outside development, and never run an endpoint that compiles code as a service account |
| SP-05 | Real interpreter state, including the import machinery, is reachable from the sandbox through any helper function it provides, so the filter protects nothing | Critical | Isolate untrusted code in a separate process or container with no ambient authority; a source filter in the same interpreter cannot enforce a boundary |
| SP-06 | A model loader running as root opens the library named by a manifest, and the manifest lives in a directory the inference account can write | Critical | Verify artefact signatures before loading, allowlist the libraries a manifest may name, and ship models read only from a path the service account cannot modify |
| SP-07 | A systemd path unit re-runs the loader whenever the manifest changes, so any write to the package is effectively a privileged action | High | Trigger the reload from a verified release artefact or an authenticated operation, not from a mutable file watch |
| SP-08 | No monitoring distinguishes a legitimate model update from an arbitrary one, and guardrail test executions are not alerted on | Medium | Log and alert on package writes, loader invocations and guardrail test calls, including the key that made the call |

## Attack Path

An unauthenticated request to the auto login route returns a superuser token for the flow builder. A flow containing a custom component executes a command in the application container under the account the service runs as. That container's environment holds the model key the application uses, and the address it targets belongs to the host. The host's model proxy exposes a guardrail test endpoint that compiles the caller's code; reconstructing the blacklisted names and rewriting a generator's bytecode recovers the interpreter's import machinery, which executes commands as the proxy's service account and yields the first flag. The host also runs a model loader as root, watching a manifest inside a directory owned by that service account. Adding a compiled library to the manifest's custom operations list causes the root process to open it, and the library's constructor runs as root and reads the second flag.

## Positive Observations

- The application container is not privileged in the ways that usually matter: no container control socket, no Linux capabilities in the effective set, and no capability granted on any file inside the image.
- The application database and its entry point are mounted from the host, and both are root owned, so container write access to the database is a data integrity question rather than an execution path.
- The proxy restricts which models a caller may name, and it refuses client supplied base addresses, which limited the reachable surface of that service to the single configured model and the guardrail test endpoint.
- Administrative endpoints on the proxy that require a database were unavailable, which removed a class of routes from the assessment entirely.

## Recommendations, in Priority Order

1. Treat every deployment default as a security decision. The first finding is not a bug in the product; it is the product behaving as documented on a deployment that accepted the default.
2. Upgrade the model proxy and remove the code compiling endpoint. Confirm by testing that the endpoint is gone rather than by reading a version string.
3. Separate the account that runs inference from the directory that holds the model artefacts. Ship models read only from a root owned path, and verify signatures before loading.
4. Move the reload trigger off a file watch and onto an authenticated release step.
5. Enforce secret delivery at run time for the application, and review what each issued key can reach.
6. Add monitoring for model package writes, loader invocations and guardrail executions.

## Scope and Method

The assessment covered the assigned lab host and the services reachable from it. No production system, third party service or shared infrastructure was tested. Every step was re-executed against the assigned host, and the public advisory for the proxy issue was used as the starting hypothesis and then confirmed on the target. Credentials, tokens and flags are omitted from this report and from the accompanying writeup and proof of concept.
