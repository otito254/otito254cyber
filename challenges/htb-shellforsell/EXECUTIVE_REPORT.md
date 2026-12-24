# ShellForSell :  Executive Report
# HTB Easy Sherlock / WordPress wp2shell Compromise Lab

**Challenge:** ShellForSell (HTB Sherlock)
**URL:** https://app.hackthebox.com/sherlocks/ShellForSell
**Difficulty:** Easy (4.7 / 26 ratings)
**XP:** 591
**Status:** Complete :  all 14 tasks answered
**Investigation date:** 2026-07-31 (UTC)
**Target:** `admsrv01.htb` :  internal multi-purpose server (Apache2 + nginx + PHP + MySQL + WordPress)

---

## 1. Executive Summary

During an authorized forensic assessment of the Alliance Systems internal server `admsrv01.htb`, a UAC triage image was analyzed following a suspected compromise. The investigation confirmed a **full WordPress-to-OS takeover** via the `wp2shell` exploit chain: an unauthenticated attacker chained a REST API batch-route confusion flaw with a SQL injection to create an administrator account, upload a PHP webshell, and achieve OS-level remote code execution. The attacker then pivoted to interactive SSH access as root (password reuse), dumped all databases, established persistent SSH-key access, and exfiltrated database credentials.

**All 14 Sherlock tasks were answered** with timestamps, counts, CVEs, file paths, and attacker identity recovered from the triage image.

**Assessment status:** Complete :  evidence extracted, timeline reconstructed, all tasks submitted.

---

## 2. Business Impact

| Impact Area | Assessment |
|-------------|------------|
| **Confidentiality** | HIGH :  All WordPress and system databases dumped (`mysqldump --all-databases > config.sql`, 1.4 MB); database credentials exposed via `wp-config.php`; SSH host fully compromised. |
| **Integrity** | HIGH :  Unauthorized WordPress administrator created; malicious `wp2shell_*` plugin deployed; `/root/.ssh/authorized_keys` modified for persistence; web content and database altered. |
| **Availability** | LOW :  No denial of service observed; server remained operational throughout. |
| **Detectability** | HIGH (offline) :  The attack left clear traces in Apache access logs, `debug.log`, `auth.log`, `.bash_history`, and filesystem MAC times, but only via retrospective triage of the image. |

The compromise is **complete**: from unauthenticated external attacker to root shell and full database exfiltration in roughly 18 minutes (09:09 → 09:27).

---

## 3. Technical Findings

### 3.1 Attack Timeline (UTC)

| Time | Activity |
|------|----------|
| `09:09:22` | Enumeration begins :  WPScan `GET /` from `192.168.72.131` |
| `09:10:04–09:10:06` | Credential stuffing :  45 `POST /wp-login.php` attempts |
| `09:15:14` | Vulnerability exploited :  first `/batch/v1` request (CVE-2026-63030 + CVE-2026-60137) |
| `09:16:04` | Administrator account `wp2_9340b7bbc696` created via `wp_insert_user` |
| `09:16:08` | First OS-level RCE :  `c=id` on test shell `wp2shell_3bc0ab20` (HTTP 200) |
| `09:16:20` | Primary administrator `wp2_758d54eed8a9` created |
| `09:16:24–09:18:38` | Primary shell `wp2shell_767ea7d9` used for `pwd`, `uname`, `ls`, `cat /etc/passwd`, `ps aux` |
| `09:23:10` | Privileged SSH login as `root` (password reuse: blog ↔ system) |
| `09:27:23` | Database dumped :  `mysqldump -u root -p --all-databases > config.sql` |
| `09:33:41` | `config.sql` re-read during SSH session |

### 3.2 Exploit Chain (CVE-2026-60137 + CVE-2026-63030)

`debug.log` records the SQL injection reaching `WP_Query->get_posts` through `WP_REST_Server->serve_batch_request_v1`:
```
WHERE 1=1 AND wp_posts.post_author NOT IN (1) AND 1=0 UNION ALL SELECT ...
```
The exploit injected spoofed timestamps (`2020-01-01 00:00:00`, hex `0x323032302d30312d30312030303a30303a3030`) and used the changeset/publish flow to escalate to administrator, then uploaded a malicious plugin for code execution. Neither CVE alone yields pre-auth RCE :  the chain is required.

### 3.3 Key Artifacts Recovered

| Artifact | Location | Significance |
|----------|----------|--------------|
| Apache access logs | `[root]/var/log/apache2/access.log.{1,2.gz}` | Full attacker timeline (enumeration, stuffing, exploit, shell) |
| WordPress debug log | `[root]/.../wp-content/debug.log` | SQLi + batch route confusion + user creation |
| Bash history | `[root]/root/.bash_history` | Attacker commands: `cat wp-config.php`, `mysqldump`, SSH setup |
| Authorized keys | `[root]/root/.ssh/authorized_keys` | Persistence key; comment `root@kali` = attacker identity |
| Bodyfile (MAC times) | `bodyfile/bodyfile.txt` | `/root/config.sql` crtime `09:27:23` (dump created) |
| `wp-config.php` | `[root]/var/www/html/wordpress/wp-config.php` | DB credential source |

### 3.4 Attacker Identity

- Source IP: `192.168.72.131`
- SSH key comment: `root@kali` → **user: `root`, hostname: `kali`**
- Primary WordPress admin (majority of operations): `wp2_758d54eed8a9`

---

## 4. Answers Summary (Submitted to Sherlock)

| # | Task | Answer |
|---|------|--------|
| 1 | Enumeration start | `2026-07-31 09:09:22` |
| 2 | Credential-stuffing attempts | `45` |
| 3 | Chained CVEs (ascending) | `CVE-2026-60137, CVE-2026-63030` |
| 4 | Vulnerability exploited | `2026-07-31 09:15:14` |
| 5 | Spoofed timestamp | `2020-01-01 00:00:00` |
| 6 | First OS-level RCE | `2026-07-31 09:16:08` |
| 7 | Primary web shell path | `/var/www/html/wordpress/wp-content/plugins/wp2shell_767ea7d9/wp2shell_767ea7d9.php` |
| 8 | Privileged login | `2026-07-31 09:23:10` |
| 9 | Persistence file | `/root/.ssh/authorized_keys` |
| 10 | DB credential-access file | `/var/www/html/wordpress/wp-config.php` |
| 11 | DB dump command | `mysqldump -u root -p --all-databases > config.sql` |
| 12 | Database dumped | `2026-07-31 09:27:23` |
| 13 | WordPress admin username | `wp2_758d54eed8a9` |
| 14 | Attacker user, hostname | `root, kali` |

---

## 5. Remediation Recommendations

### Immediate (0–24 hours)
1. Take the server offline; restore WordPress core from a known-clean source.
2. Remove all `wp2shell_*` plugin directories from `wp-content/plugins/`.
3. Delete the unauthorized administrator `wp2_758d54eed8a9` (and `wp2_9340b7bbc696`); audit all `wp_users`.
4. Remove unauthorized keys from `/root/.ssh/authorized_keys`; audit all users' `authorized_keys`.
5. Rotate all database credentials exposed in `wp-config.php`; delete `/root/config.sql`.
6. Disable `PermitRootLogin`; enforce SSH-key-only authentication; enforce unique passwords per service.

### Short-term (1–4 weeks)
1. Update WordPress to ≥ 6.9.5 / ≥ 7.0.2 (patches CVE-2026-60137 + CVE-2026-63030).
2. Restrict unauthenticated access to `/wp-json/batch/v1` via WAF or server config.
3. Set `DISALLOW_FILE_EDIT` and `DISALLOW_FILE_MODS` in `wp-config.php`.
4. Deploy file-integrity monitoring (AIDE/tripwire) on `wp-config.php`, `wp-content/plugins`, and `/root/.ssh/`.

---

## 6. Conclusion

The lab demonstrates how two chained WordPress core vulnerabilities (`CVE-2026-63030` + `CVE-2026-60137`) enable an unauthenticated attacker to progress to OS-level RCE, database exfiltration, and root persistence in under 20 minutes. All 14 Sherlock tasks were solved from offline triage artifacts, and the attacker (`root@kali`, `192.168.72.131`) was identified. Remediation above will close the exploited path and reduce the risk of recurrence.
