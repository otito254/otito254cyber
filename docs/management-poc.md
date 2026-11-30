# PoC: HTB Management

**Authorized lab use only.** These helpers reproduce the individual primitives we used. They do not send the OpenAM deserialization payload; that part is documented in `Technical-Writeup.md` because it requires a JDK and target-specific build.

## Prerequisites

- HTB VPN connected and Management running.
- Python 3 with `cryptography`, `pynacl`, `paramiko` (already available in this environment).
- `app.enc` downloaded from `https://management.htb/assets/app.enc` for the first helper.

## Helpers

```bash
# 1. Decrypt the SPA bundle using the key shipped in index.html
python3 poc/decrypt_bundle.py app.enc --grep management.htb

# 2. Decrypt GLPI's stored LDAP bind password
python3 poc/decrypt_glpi.py <base64-blob> /opt/glpi/config/glpicrypt.key
# expected: <redacted>

# 3. From an SSH session as owen, mirror /root via the sudo wildcard
python3 poc/root_read.py <machine-ip>
# expected: prints /tmp/root-copy/root.txt
```

## What the PoCs prove

1. Client-side "encryption" leaks the SSO hostname. The key is in the page source.
2. GLPI's encrypted secret is recoverable with its own key file, and the plaintext is reused as an OS password.
3. A passwordless sudo rule with a trailing wildcard can be argument-injected to read root-owned files.

## Full RCE PoC

The OpenAM deserialization exploit (`jato.clientSession` → shaded Click → `TemplatesImpl`) needs a JDK 21-target build and a CONNECT proxy for the vhost. See `Technical-Writeup.md` section 2 for the exact build flags and delivery command.
