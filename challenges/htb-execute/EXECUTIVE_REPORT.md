# Execute :  EXECUTIVE_REPORT.md
## Management Summary

### Challenge: Execute
- **Difficulty:** Easy (4.8★, 260 XP)
- **Category:** Binary Exploitation (pwn)
- **Status:** SOLVED
- **Flag:** `HTB{627a1c37099baa54ef3b750fab38910b}`

### Executive Summary
The "Execute" binary reads up to 60 bytes into a stack buffer and, because it was compiled with an executable stack (`-z execstack`), immediately executes that buffer as code. The only protection is a byte blacklist that rejects input containing 16 specific values :  including the letters needed to write `/bin/sh`, `flag`, and the byte for the `execve` syscall. However, the blacklist is applied only to the single initial read. Our payload uses its first small stage to read a second, unrestricted payload from the same socket via a normal `read()` call and jumps to it, bypassing the filter entirely and spawning a shell.

### Vulnerability
- **Root cause:** untrusted input is executed as code on an executable stack.
- **Weak control:** a naive byte blacklist rather than a real mitigation (no NX, no sandbox, no input validation of intent).
- **Bypass:** the check is not re-applied to data the program reads later through its own syscall.

### Impact
- Arbitrary command execution as the challenge user (`ctf`, uid 1000) on the target host.
- Full read of the flag file (`/home/ctf/flag.txt`).

### Remediation
- Enable **NX/DEP** (never `-z execstack`) so the stack is non-executable; use a ROP/JOP chain or ret2libc instead of injecting code.
- Do not execute user-controlled buffers under any circumstances.
- Replace any byte blacklist with proper mitigation: memory permissions, address randomization (ASLR/PIE), and a sandboxed execution context.
- If input must be executed, constrain it to a strict allowlist of safe operations, not a denylist of bytes.
