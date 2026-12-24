# POC :  TrueSecrets

## Solver script (bash)
```bash
#!/bin/bash
set -e
RAW=TrueSecrets.raw
OUT=/tmp/ts
mkdir -p $OUT
vol -f $RAW -o $OUT windows.dumpfiles --pid 2176 >/dev/null 2>&1
cd $OUT
unzip -o file.0x843f6158.0x839339d0.DataSectionObject.backup_development.zip.dat -d extracted >/dev/null
sudo cryptsetup --type tcrypt open extracted/development.tc tcvol <<< "X2Hk2XbEJqWYsh8VdbSYg6WpG9g7"
sudo mkdir -p /mnt/tcvol
sudo mount /dev/mapper/tcvol /mnt/tcvol
KEY=$(printf 'AKaPdSgV' | xxd -p)
IV=$(printf 'QeThWmYq' | xxd -p)
for f in /mnt/tcvol/malware_agent/sessions/*.enc; do
  while IFS= read -r line; do
    [ -z "$line" ] && continue
    echo "$line" | base64 -d | openssl des-cbc -d -K $KEY -iv $IV 2>/dev/null
    echo
  done < "$f"
done
```