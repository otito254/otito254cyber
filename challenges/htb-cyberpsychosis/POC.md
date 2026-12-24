# HTB Cyberpsychosis :  PoC / Solver

## Goal
Retrieve the hidden flag from the diamorphine rootkit-implant target
`154.57.164.73:34653`.

## Method
The `diamorphine` LKM rootkit hides any filesystem entry whose name starts with
`psychosis` via a hooked `getdents`/`getdents64`. The hidden directory
`/opt/psychosis/` holds `flag.txt`. Direct path access (`cat`) bypasses the
`getdents` hook, so the flag is readable even while the hook is active.

## Solver (run locally)

```bash
#!/bin/bash
# Cyberpsychosis solver :  retrieve flag from target serial console
HOST=154.57.164.73
PORT=34653

# Wait ~25s for the VM to reach a shell prompt, then send a short command.
run() {
  (sleep 25; printf '%s\n' "$1") | nc -w 35 "$HOST" "$PORT" 2>&1 | tail -5
}

# 1) Confirm the hidden directory exists (direct path, bypasses getdents hook)
run 'cat /opt/psychosis'

# 2) Retrieve the flag
run 'cat /opt/psychosis/flag.txt'
```

Expected output for step 2:
```
HTB{N0w_Y0u_C4n_S33_m3_4nd_th3_r00tk1t_h4s_b33n_sUcc3ssfully_d3f34t3d!!}
```

## Verification
- `diamorphine.ko` strings contain the magic `psychosis`
  (`0x69736f6863797370`)
- Target kernel `5.15.0-82-generic` matches module vermagic
- `cat /opt/psychosis` → `Is a directory` (confirms hidden dir exists)
- `cat /opt/psychosis/flag.txt` → returns the flag above

## Notes / constraints
- Do NOT run `exit` on the target (panics the kernel: "Attempted to kill init").
- Do not redirect to `/dev/null` (not writable).
- Keep commands short (< 80 chars); long lines are mangled by the serial shell.
- One `nc` connection at a time; wait ~25s for VM boot between connections.
