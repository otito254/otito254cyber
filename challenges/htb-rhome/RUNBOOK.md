# RUNBOOK :  Rhome (HTB Crypto, Easy)

## Challenge metadata
- **Challenge:** Rhome
- **Category:** Crypto
- **Difficulty:** Easy (user-rated 4.9/5)
- **XP:** 260
- **Target (example instance):** `154.57.164.82:42400` (instances reassign; verify current host/port on the HTB page)
- **Files:** `a12c7355-a656-4954-9af0-97790d4abb55.zip` (password: `hackthebox`)
- **Flag:** `HTB{945dc7a40d80072c42dd8657e210ef81}`

## Goal
Recover the AES-ECB plaintext flag encrypted by the remote service. The service runs a Diffie-Hellman key exchange with deliberately smooth parameters.

## Environment / prerequisites
- Linux (Parrot OS), Python 3
- `pycryptodome` (`Crypto`), `sympy` optional (a pure-Python Pollard rho is included in the solver)
- Network access to the challenge instance host/port (HTB Machines VPN if required)

## Quickstart
1. Unzip the attachment with the provided password:
   ```bash
   unzip -P hackthebox a12c7355-a656-4954-9af0-97790d4abb55.zip -d crypto_rhome
   ```
2. Inspect `crypto_rhome/server.py` :  it implements a DH exchange and AES-ECB encryption of the flag.
3. Run the solver against the current instance host/port:
   ```bash
   python3 solve.py            # edit HOST/PORT at the top if needed
   ```
4. Capture the printed `FLAG:` and submit to HTB.

## The service (menu)
```
1. Get parameters   -> prints p, g, A, B
2. Reset parameters -> regenerates a NEW DH instance (do NOT use between steps 1 and 3)
3. Get Flag         -> prints "encrypted = <hex>" for the current instance
```
Key point: options 1 and 3 must be done on the **same** DH instance (don't pick 2 in between).

## Vulnerability summary
`p = 2*q*r + 1` with a **42-bit** prime `q`. The generator `g = h^(2r) mod p` has order `q`, so all DH values lie in a subgroup of order ~2^42. The discrete log is trivially solvable with baby-step giant-step (~2^21 operations). Recovering `a` from `A` gives the shared secret `ss = B^a`, which decrypts the flag.

## Operational notes / troubleshooting
- **Connection refused:** the instance isn't running or has reassigned. Re-check the host/port on the HTB page and restart the instance if needed.
- **Timeout on flag read:** the socket buffers the menu prompt; the solver uses a "read until `encrypted = `" marker to swallow it. If still flaky, increase the socket timeout.
- **Wrong flag:** ensure you did not press "2. Reset parameters" after option 1 (params and ciphertext must share the same `a,b`).
- **BSGS slowness:** ~5s typical; it builds a dict of ~2^21 entries. Memory is modest but not trivial.

## Files
- `solve.py` :  working solver (connect → params → factor `p-1` → BSGS → decrypt)
- `POC.md` :  self-contained exploit description/solver
