# RUNBOOK :  TrueSecrets (HTB Forensics)

## Objective
Recover the custom C2 server source code and flag from a Windows 7 memory capture.

## Environment
- Memory dump: TrueSecrets.raw (Windows 7 SP1 x86)
- Tools: Volatility 3, cryptsetup (tcrypt), openssl, unzip

## Steps

1. Identify OS profile:
   ```
   vol -f TrueSecrets.raw windows.info
   ```

2. List processes; note TrueCrypt.exe (PID 2128) and 7zFM.exe (PID 2176):
   ```
   vol -f TrueSecrets.raw windows.pslist
   ```

3. Recover TrueCrypt cached password:
   ```
   vol -f TrueSecrets.raw windows.truecrypt
   # => X2Hk2XbEJqWYsh8VdbSYg6WpG9g7
   ```

4. Dump 7zFM files to recover development.tc:
   ```
   vol -f TrueSecrets.raw -o dump windows.dumpfiles --pid 2176
   unzip dump/file.0x843f6158.0x839339d0.DataSectionObject.backup_development.zip.dat -d extracted/
   ```

5. Mount TrueCrypt volume:
   ```
   sudo cryptsetup --type tcrypt open extracted/development.tc tcvol
   # password: X2Hk2XbEJqWYsh8VdbSYg6WpG9g7
   sudo mount /dev/mapper/tcvol /mnt/tcvol
   ```

6. Read AgentServer.cs to find DES key/IV:
   - Key: AKaPdSgV
   - IV: QeThWmYq

7. Decrypt session logs:
   ```
   for f in /mnt/tcvol/malware_agent/sessions/*.enc; do
     while IFS= read -r line; do
       [ -z "$line" ] && continue
       echo "$line" | base64 -d | openssl des-cbc -d -K $(printf 'AKaPdSgV'|xxd -p) -iv $(printf 'QeThWmYq'|xxd -p)
       echo
     done < "$f"
   done
   ```

8. Flag found in de008160-66e4-4d51-8264-21cbc27661fc.log.enc:
   ```
   HTB{570r1ng_53cr37_1n_m3m0ry_15_n07_g00d}
   ```

## Cleanup
```
sudo umount /mnt/tcvol
sudo cryptsetup close tcvol
```