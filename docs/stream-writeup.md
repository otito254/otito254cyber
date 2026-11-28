# Stream: Technical Writeup (Public Copy)

**Target:** HTB Stream, Medium Linux · **Authorized lab exercise only**
**Chain:** Spring Boot Actuator heapdump to ClickHouse credentials, AIDX XXE to Kafka config, credential reuse to SSH, then root drainer formatter hijack to root.

> Public writeups were treated as hypotheses. Every step below was re-executed against the assigned lab host. Credentials and flags are redacted.

## 1. Reconnaissance

Full TCP scan showed only 22/tcp (OpenSSH 9.6p1 Ubuntu) and 80/tcp (nginx 1.24.0 Ubuntu). Port 80 redirected to `api.htb-airport.htb`, whose JSON identified a `terminal-edge-gateway` Spring Boot service. A second vhost, `db.htb-airport.htb`, answered as ClickHouse HTTP.

## 2. Actuator heapdump

`GET /actuator` with the API host header listed a `heapdump` endpoint. The dump was downloaded and searched with `strings`. Configuration objects for the application's H2 data source contained a ClickHouse service account and its password. The credentials were verified live against the ClickHouse vhost with `SELECT currentUser()`.

## 3. XXE in the AIDX parser

The ClickHouse account had `SELECT, INSERT` on `partner_feed.*`. Its raw and parsed tables revealed a Kafka to parser to ClickHouse pipeline. Inserting a benign AIDX XML record into `flightleg_raw_kafka` produced a parsed row in `flightleg_json` within seconds.

The parser used `lxml` with DTD loading and entity resolution enabled. Placing an external entity in an element text node caused the resolved file content to appear in the `event` JSON stored in ClickHouse. Reading `/etc/hostname` returned the hostname `stream`, confirming in-band file read.

## 4. Kafka config to SSH foothold

The same XXE channel read `/opt/kafka_2.13-4.3.1/config/server.properties`. Its SASL/PLAIN listener configuration held a service credential. The account name matched a local system user, and the credential was verified over SSH. The foothold identity was `uid=1000(svc-infra)`.

## 5. Local escalation surface

The user had no sudo rights. Enumeration found `aidx-dlq-drainer.timer`, which runs every two minutes as root and calls `python3 /opt/ops/dlq_drainer.py`. That script executes a formatter at `/var/lib/clickhouse/user_files/aidx_quarantine.py` as root. The directory is writable only by ClickHouse, so the default ClickHouse account was the missing privilege.

The default account password is read by the root drainer and passed to `clickhouse-client`. A high-frequency `/proc` reader captured the short-lived process command line, and the credential was verified against the ClickHouse HTTP vhost. The default account had the `FILE` privilege.

## 6. Root

The original formatter was backed up. Using the default ClickHouse account, the formatter was overwritten through `INSERT INTO TABLE FUNCTION file(...)` with a small Python payload that creates a SUID bash. A malformed-root AIDX record was inserted into the raw Kafka table so the parser would place it in the DLQ. On the next timer tick, the root drainer executed the payload. The resulting binary reported `euid=0(root)`, and both proof files were captured.

The formatter was restored, and temporary payloads and capture files were removed.

## 7. Defensive takeaways

- Do not expose Spring Boot Actuator `heapdump` outside a management network. It leaks configuration secrets in plain text.
- Disable DTD loading and entity resolution in XML parsers, or use `defusedxml`. Reject `DOCTYPE` in untrusted input.
- Never store service credentials in plaintext broker configuration, and never reuse a service credential as a system login.
- Pass secrets by file or environment with strict permissions, not as command-line arguments. Process arguments are readable from `/proc`.
- Root services must not execute interpretable files from directories writable by lower-privilege accounts.
- Grant ClickHouse `FILE` only where required, and keep `user_files` outside any root execution path.

## Evidence handling

Flags and credentials were saved only in the local workspace and submitted through the authorized lab interface. No secret values appear in this document.
