# Protein Cookies :  Runbook

## Target
- Host: 154.57.164.74:33623
- Source: crypto_protein_cookies (Flask/Python 2.7)

## Vulnerability
Length-extension attack on SHA-512 used as a MAC: `sha512(secret + payload)` with no HMAC. Cookie format: `base64(payload).base64(sha512(secret+payload))`. Secret length = 16 bytes.

## Steps
1. Fetch guest cookie:
   `curl -s -c cookies.txt http://154.57.164.74:33623/`
   Cookie payload decodes to `username=guest&isLoggedIn=False`.
2. Length-extend with `hashpumpy`:
   - hexdigest = decoded hash
   - key length = 16
   - suffix = `&isLoggedIn=True`
   - `hashpumpy.hashpump(hexdigest, payload, suffix, 16)`
3. Re-encode forged cookie: `base64(new_msg).base64(new_hex)`.
4. Request `/program` with forged cookie → `flag.pdf`.
5. Extract text: `pdftotext flag.pdf -` → flag.

## Flag
`HTB{l1ght_w31ght_b4b3h!}`