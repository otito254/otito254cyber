# Nimbus: Technical Writeup (Public Copy)

**Target:** HTB Nimbus, Hard Linux · **Authorized lab exercise only**
**Chain:** Server-side URL fetch to cloud metadata credentials, SQS job injection, unsafe YAML deserialization in a worker, then a privileged build container escape to host root through `core_pattern`.

> Public writeups were treated as hypotheses. Every step below was re-executed against the assigned lab host. Credentials, tokens and flags are redacted.

## 1. Reconnaissance

A full TCP scan returned every port filtered on the first pass because the instance was still booting. A rescan after the boot window found 22/tcp (OpenSSH 9.6p1 Ubuntu) and 80/tcp (nginx 1.24.0 Ubuntu). Port 80 redirected to `nimbus.htb`, an "internal job scheduler" with `/jobs`, `/jobs/preview`, `/login` and `/api/v1/health`.

The health endpoint returned three service records, all pointing at `http://aws.nimbus.htb`. That host answered with an STS-style XML error, so the application was fronting an AWS-compatible emulator. A virtual host sweep found no other names.

## 2. SSRF in the job preview

`POST /jobs/preview` accepts either a pasted YAML body or a URL, fetches the URL server-side and echoes the raw response into the page. Two checks guarded the fetch: the URL had to end in `.yaml` or `.yml`, and a list of internal names was rejected.

A query string ending in `.yaml` satisfied the suffix check without changing the request path. The address check compared the literal string, so the decimal form `2852039166` and the octal form `0251.0376.0251.0376` both resolved to the link-local metadata service without matching the denylist. Direct requests to `127.0.0.1`, `localhost` and `aws.nimbus.htb` were refused, which made the encoding bypass straightforward to confirm.

## 3. Metadata credentials

The metadata service returned a single role, `nimbus-web-role`, and its credential document with `AccessKeyId`, `SecretAccessKey` and `Token` valid for roughly six hours. The identity was verified with `sts get-caller-identity` against the emulator endpoint.

The role allowed `sqs:ListQueues`, `sqs:GetQueueUrl` and `sqs:SendMessage` on `nimbus-jobs`. S3, IAM, Lambda and ECS were denied. The queue URL leaked the internal hostname `floci:4566`, which identified the emulator and the account.

## 4. Job injection and worker RCE

The worker source was published in the artifact bucket at `nimbus-dev-artifacts/source/worker.py`. It parsed each message with `yaml.load(body, Loader=yaml.Loader)` and then ran the `script` field through `subprocess.run(["python3", "-c", script])`. Any message on the queue was therefore arbitrary Python.

A job with a `name` and a `script` reached the worker, first as `!!python/object/apply:os.system` callbacks to a listener, then as a reverse shell. The shell was `uid=1000(worker)` inside a container with no capabilities, no Docker socket and a read-only bind of the host's `/etc/hosts`. The user flag was readable at `/home/worker/user.txt`.

## 5. Emulator control plane

From the worker container the emulator was reachable directly on its bridge address. Unauthenticated calls were accepted for S3 bucket listing and object PUT on `nimbus-dev-artifacts`, plus SQS, SSM, Lambda and ECS. A Lambda invocation ran as `uid=0` in a container spawned on the host's Docker daemon, which showed the next boundary was the control plane rather than the Linux host.

## 6. CodeBuild and privilege retention

CodeBuild projects were also accepted unauthenticated. A privileged build container started, but the image entrypoint dropped to an unprivileged user through `gosu`, and the build phase then failed because the container had already exited. The failure text differed by configuration, which was the clue: `cannot exec in a stopped container` on the control run, and a working directory error once an environment variable was supplied.

The entrypoint decided whether to drop privileges by shelling out to `id`. Exporting `BASH_FUNC_id%%` with the value `() { echo uid=1000; }` made that check report a non-root uid, the drop was skipped, and the build commands ran as `uid=0`. Logs from earlier attempts confirmed both failure modes, including `failed switching to "floci"` and `mkdir: cannot create directory '/codebuild': Permission denied`.

## 7. Host root

Inside a privileged container `/proc/sys` is writable. The container's overlay upper directory was read from `/proc/mounts`, a one-line script that copies `/root/root.txt` was written to it, and `/proc/sys/kernel/core_pattern` was pointed at `|<upperdir>/exploit.sh`. A deliberate `SIGSEGV` made the host kernel run that script as root, which wrote the flag to a world-readable file on the overlay. The flag was read back from inside the container.

The image shipped no `mount` binary, so reading the host disk directly was not an option and the overlay write was the working path.

`core_pattern` was left pointing at that path because restoring it requires the same privilege the escape just borrowed. A machine reset clears it, and that reset is the cleanup step for this chain.

## 8. Defensive takeaways

- Resolve the URL and validate the resolved address, not the string. Reject every encoding of link-local, loopback and RFC1918 space, and repeat the check after redirects.
- Keep the metadata service off the web tier's route where possible. Require IMDSv2 with a hop limit of one otherwise.
- Scope job submission roles to the queue they need, validate the message schema, and never deserialize untrusted input with `yaml.load`. Use `safe_load` plus an explicit schema.
- Do not run a cloud emulator as a shared, unauthenticated control plane. Segment it from workload networks and require credentials even in development.
- Privileged build containers remove the container boundary. Disable privileged mode, drop capabilities and mount `/proc/sys` read only.
- A privilege decision must not depend on a program resolved through `PATH` or an exported shell function. Use absolute paths, and make the check in a language that cannot be redefined by the environment.
- Alert on `core_pattern` changes. Any process with `CAP_SYS_ADMIN` can point it at attacker code, and the host kernel runs that code as root.

## Evidence handling

Flags were saved only in the local workspace and submitted through the authorized lab interface. No secret values appear in this document.