#!/usr/bin/env python3
"""Authorized-lab PoC: decrypt Management SPA bundle with the key from index.html."""
import argparse
import base64
import re

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

KEY = base64.b64decode("<redacted>")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bundle")
    ap.add_argument("--grep", default=None)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    raw = base64.b64decode(open(args.bundle, "rb").read().strip())
    js = AESGCM(KEY).decrypt(raw[:12], raw[12:], None)
    print(f"[+] decrypted {len(js)} bytes (IV={raw[:12].hex()})")

    if args.out:
        open(args.out, "wb").write(js)
        print("[+] written to", args.out)
    if args.grep:
        for hit in sorted(set(re.findall(r"[\w.-]*" + re.escape(args.grep) + r"[\w.-]*",
                                        js.decode(errors="replace")))):
            print("   ", hit)


if __name__ == "__main__":
    main()
