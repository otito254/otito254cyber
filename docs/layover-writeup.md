# Layover: Technical Writeup (Public Copy)

**Target:** HTB Layover, Medium Linux · **Authorized lab exercise only**
**Chain:** RDP jumpbox to open-WiFi credential capture to Craft CMS authenticated RCE to decrypt relay password to SSH to CUPS LPE to root

> Public writeups were treated as hypotheses; every step was re-executed against the assigned lab host. Secrets and flags are redacted.

## 1. Entry
Only 22/tcp and 3389/tcp were exposed. SSH rejected the provided `contractor` credentials; RDP accepted them. FreeRDP 3.x failed session finalization against this xrdp server, so a portable `rdesktop` client was used. On the jumpbox `airside-ws01`, `contractor` had `sudo ALL`, `netdev`, and `wireshark` groups.

## 2. Wireless credential capture
`iw dev` showed `wlan2` (managed) and `wlan3` (free). Joined the open SSID `HTB International WiFi` on `wlan2` (channel 6), created monitor interface `mon0` on the same channel, and captured ~35 seconds of traffic. tshark found a cleartext HTTP POST to `/miles/login.php` with valid web credentials for `jenny`.

## 3. Craft CMS RCE (CVE-2026-44011)
`portal.international.htb` (`10.13.37.10`) ran Craft CMS 5.9.8. The two-stage public PoC (`khush-613/CVE-2026-44011-poc`) exploits Yii2 behavior injection in `/admin/actions/element-search/search`. Verified command execution as `www-data` on `portal`, with output POSTed back to a listener on the jumpbox.

## 4. Credential chain
Read `/var/www/portal/.env` for `CRAFT_SECURITY_KEY` and DB credentials. Queried `htbairways_settings` for `mailRelayPassword`; base64-decoded the blob and ran `yii\base\Security::decryptByKey()` with the security key to recover `aporter`'s SSH password. SSH as `aporter` yielded the user proof file.

## 5. CUPS privilege escalation (CVE-2026-34990)
`cupsd` ran as root with a world-writable socket. The public PoC (`predyy/CVE-2026-34990`) coerced a `Local` auth token, created a printer with `device-uri=file:///etc/sudoers.d/...`, and submitted a print job containing a NOPASSWD sudoers rule. `sudo -n id` then returned `uid=0(root)`; the root proof file was captured. The sudoers backdoor and temporary scripts were removed.

## 6. Defensive takeaways
Never send application credentials over open WiFi in cleartext; disable WEP/open guest networks or force HTTPS/HSTS; patch Craft CMS; keep `.env` secrets out of web-accessible paths and rotate them on exposure; restrict CUPS socket permissions and patch CUPS; don't give jump-box users blanket sudo.
