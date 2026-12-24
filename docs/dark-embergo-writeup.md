# Dark Embargo :  Technical Writeup (Public Copy)

**Platform:** Hack The Box · **Category:** Web · **Difficulty:** Medium · **Reward:** 300 XP
**Target:** HTB spawn (address withheld in this public copy)
**Captured:** 2026-12-10 · **Flag:** withheld in this public copy

> Authorized lab work. This documents a Hack The Box challenge used for practice; the techniques are for authorized testing only.

> This is a sanitized public copy. The flag value and the spawned target address are intentionally omitted. The full chain was verified against the live spawn; the local working record retains the captured values.

## 1. Summary

The challenge ships a static maintenance brochure page with no PHP code, no forms, and no obvious input. The only lead is `X-Powered-By: PHP/8.4.26` on an Apache 2.4.69 (Debian) server. The page is still processed by Apache `mod_php`, so PHP's request parser and `session.upload_progress` handler run for every request.

The chain is the publicly documented PHP2Shell exploit for CVE-2026-109618 and CVE-2026-109619. An OOM fatal corrupts a HashTable bucket, and a post-startup fatal leaves session globals pointing into freed memory. By saturating 149 of 150 Apache workers, leaking the ZendMM and `libphp.so` bases through a 600 KB `Set-Cookie`, arming the dangling `$_SESSION` with 880 nested empty-file fields, and firing a spray of fake `zend_reference` values plus a fake `zend_array` whose `pDestructor` is `zif_system`, the exploit obtains `system()` execution as `www-data`. The command `cat /flag.txt>/var/www/html/fx` was read back over HTTP.

## 2. Provided files and deployment

```
web_dark_embargo/
├── index.php      17,778-byte static brochure page (no <?php tags)
├── Dockerfile     FROM php:8.4.26-apache; copies index.php and flag.txt
├── flag.txt       a shipped placeholder (redacted here)
└── build_docker.sh
```

The Dockerfile uses the stock `php:8.4.26-apache` image, copies the brochure page and a placeholder flag, and exposes port 80. The shipped `flag.txt` is a local test value; the remote `/flag.txt` is a different value. The public archive's `index.php` contains zero `<?php` tags, but Apache still executes it through `mod_php`. The target is therefore a stock `php:8.4.26-apache` / Debian 12 / Apache 2.4.69 build with `MaxRequestWorkers 150`, `memory_limit 128M`, and `session.upload_progress` enabled.

The public PoC takes a URL and a command, contains no hardcoded target or flag, and is intended for authorized lab use only. The local working record retains the captured target and flag.

## 3. Vulnerability

Two PHP-core bugs combine:

**CVE-2026-109618 :  OOM-fatal HashTable bucket corruption.**
`_zend_hash_str_add_or_update_i()` increments `nNumUsed` before a fallible key allocation. When the key allocation raises an OOM fatal, the bucket at that index is never initialized, but the count still includes it. Request shutdown later walks `nNumUsed` entries and destroys the uninitialized bucket.

**CVE-2026-109619 :  session upload-progress state reuse.**
`php_session_rfc1867_callback()` runs inside the multipart parser before `RINIT`. If the request dies at `zend_bailout`, request shutdown is skipped and `PS(id)` / `PS(http_session_vars)` keep pointing into the freed 2 MB ZendMM chunk. The pointers survive into the next request on the same Apache child, giving a use-after-free and an arbitrary zval read/write primitive.

The pair is referred to as PHP2Shell. The first bug supplies the shutdown-time destruction; the second supplies the reachable pre-auth entry and the stale pointers. The target must be `mod_php` prefork, because PHP-FPM exits instead of running the corrupted request shutdown.

## 4. Exploit chain

1. **Saturate the worker pool.** The exploit opens 149 chunked multipart uploads and dribbles 0x100 bytes every 0.3 s, never terminating. Apache prefork's `MaxRequestWorkers 150` leaves one child free for the chain.
2. **Rotate and leak.** `rotate()` sends 129 × 1 MB `big` parts to OOM a child, then plants a clean session (`PHPSESSID=attacksessionid0001`) so the stale id is reproducible. The leak request is a ~66 MB chunked multipart body: 63 short fields, 250 fields of ~258 KB, 208 × 231 B, 100 × 15 KB, and 117 × 4 KB, followed by the progress fields and a file part. It re-OOMs the worker after the session id is allocated. The consumer sends 40 × 231 B values with `0x4000` at offset `0x78`, then a 4000 B forged value with `600000` at offset `0x90`; PHP percent-encodes 600 KB of adjacent heap into a `Set-Cookie`. The leaked cookie yields the ZendMM chunk base and the `libphp.so` base. The live values are withheld here; the local record has them.
3. **Arm the UAF.** `arm()` sends `PHPSESSID=a*32`, `PHP_SESSION_UPLOAD_PROGRESS=k0`, 115 single-byte fillers, and 880 nested empty-file fields (`files[R00000][a]…[a]`, 62 `[a]` segments). Every nested HashTable is allocated, so the ~275 KB wire body burns past 128 MB and fatals after `$_SESSION` exists. The stale globals are left dangling.
4. **Fire.** `fire()` sends 500 spray parts (`s%09d…`, 384 B each) carrying a fake `zend_reference` every 32 bytes, the 384 B fake `zend_array` with `pDestructor = libphp + 0x465370` (`zif_system`), and 495 more spray parts to bracket it, plus the session id/progress fields. The fake array's bucket doubles as a call frame and a `zend_string` holding the command at `S + 0x98` (`S_OFFSET = 0xF5398`). On teardown the chain is `zend_reference_destroy → zend_array_destroy → zend_hash_destroy → pDestructor`, and `zif_system` runs `cat /flag.txt>/var/www/html/fx`.
5. **Read the flag.** `GET /fx` returns the command output. The public PoC defaults to writing `/var/www/html/p` and fetching `/p`; the local run used `--cmd 'cat /flag.txt>/var/www/html/fx' --fetch /fx`.

The exploit script is `docs/dark-embergo-poc.py`; the constants are calibrated to the stock `php:8.4.26-apache` / Debian 12 / Apache 2.4.69 image and the challenge's 150-worker prefork pool. `ZIF_SYSTEM = 0x465370`, `ZVAL_PTR_DTOR = 0x65EB60`, and `S_OFFSET = 0xF5398`.

## 5. Verification

The public PoC was run against the spawn with the URL and a command that copied `/flag.txt` into the web root. The transcript showed a 600,000-byte `Set-Cookie` leak, a resolved chunk and `libphp` base, and then:

```
PROOF: HTB{<redacted>}
```

The flag was captured. This public copy withholds the value and the target address; the local working record retains both. The PoC prints the target flag when run against a live spawn, so captured output should not be published.

## 6. Remediation

- Upgrade to PHP 8.4.27 or later (the October 2026 security release) and to a patched Apache/OS stack. Both CVEs are fixed in that release.
- If 8.4.26 must remain, disable `session.upload_progress` (`session.upload_progress.enabled=0`) for endpoints that do not use it, and avoid the mod_php prefork + fatal-upload combination. This reduces exposure but is not a substitute for patching.
- Fix the allocation order in `_zend_hash_str_add_or_update_i()`: initialize the bucket before incrementing `nNumUsed`, and roll back the count on failure. Clear stale `PS(id)` / `PS(http_session_vars)` on a post-startup bailout, or make the session teardown refcount-safe.
- Keep flags outside the web root and outside world-readable paths. The challenge Dockerfile's `chmod 0777 /flag.txt` is a hardening weakness; the service account only needs read access if the flag must be readable by it.
- Treat WAFs and `post_max_size` as mitigation, not fixes: chunked requests bypass the body-size limit, and the bug is memory corruption inside PHP. Monitor for OOM/bailout events, oversized `Set-Cookie` values, and worker pool exhaustion.

## 7. Takeaway

A static brochure page with no forms is not a security boundary: Apache and PHP still parse every request. Default-enabled `session.upload_progress` plus a post-startup fatal turns a normal upload into a use-after-free, and the stale session state supplies both an ASLR leak and a fake destructor. The whole chain is unauthenticated and pure HTTP; the application code is irrelevant. The fix is the PHP security release, with least privilege and flag handling as defense in depth.