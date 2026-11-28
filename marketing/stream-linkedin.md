I finished the Stream lab on Hack The Box.

The first break was an exposed Spring Boot Actuator heapdump. It held credentials for an internal ClickHouse service. From there I found an AIDX XML parser that resolved external entities, so a malicious boarding-pass record could read local files and store the result in a database table I could query.

That read a Kafka configuration. The service credential in it also worked for SSH. On the host, a root systemd timer ran a Python formatter from a directory writable by ClickHouse. Using the default ClickHouse account, I replaced that formatter, triggered the DLQ path, and got root. I restored the original file and removed the payloads afterward.

The lesson: a management endpoint, a permissive parser, a reused credential, and a writable root-executed script are each a problem. Chained together, they are critical.

Full writeup, PoC, and report: [PORTFOLIO URL]

#HackTheBox #OffensiveSecurity #PenetrationTesting #CyberSecurity #LearningInPublic
