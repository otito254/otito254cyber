# WRITEUP :  TrueSecrets

## Overview
Memory forensics challenge. A Windows 7 capture contains a TrueCrypt volume password cached in RAM. The volume (development.tc) is embedded in a zip (backup_development.zip) opened by 7zFM. Mounting reveals AgentServer.cs, a C2 server using DES-CBC with a hardcoded key/IV to encrypt session logs. Decrypting the logs yields the flag.

## Steps
1. Volatility identified Windows 7 SP1 x86.
2. Process list showed TrueCrypt.exe (2128) and 7zFM.exe (2176).
3. `windows.truecrypt` plugin recovered password `X2Hk2XbEJqWYsh8VdbSYg6WpG9g7`.
4. Dumped PID 2176 files; extracted `backup_development.zip.dat` containing `development.tc`.
5. Mounted with cryptsetup (tcrypt) using recovered password.
6. Read AgentServer.cs: DES key `AKaPdSgV`, IV `QeThWmYq`.
7. Decrypted each base64 line in session .enc files with openssl DES-CBC.
8. Flag in de008160-66e4-4d51-8264-21cbc27661fc.log.enc: `HTB{570r1ng_53cr37_1n_m3m0ry_15_n07_g00d}`.