# Scrambled Payload :  Executive Report

**Challenge:** Scrambled Payload  
**Platform:** Hack The Box (Challenges)  
**Difficulty:** Very Easy  
**Category:** Malware Analysis / VBScript Deobfuscation  
**Flag:** `HTB{ScR4MBL3D_VB_Scr1PT1NG}`  
**Status:** Completed :  Flag recovered

---

## 1. Executive Summary

A VBScript payload recovered from a malware campaign was found to be heavily obfuscated ("scrambled"). Static deobfuscation reveals the script is a device-targeting logic bomb: it base64-encodes the local computer name and validates it against three hard-coded regular expressions. Only a machine whose computer name matches all patterns causes the script to print "Correct!" :  on any other device it silently quits, which is why it "appears to do nothing." The specific computer name that satisfies all patterns is `HTB{ScR4MBL3D_VB_Scr1PT1NG}`, which is the flag.

## 2. Technical Findings

| Finding | Detail |
|---------|--------|
| **Payload type** | Obfuscated VBScript (`.vbs`), single 60 KB line |
| **Obfuscation** | `Chr((a*b)mod 256)` string building, MSXML `bin.base64` decode, `Execute`, 9 scramble chunks (`+`/`*`/`xor`) |
| **Targeting mechanism** | `WScript.Network.ComputerName` → base64 → 3 RegExp checks |
| **Length check** | base64(computer name) must be exactly 36 chars |
| **Target computer name** | `HTB{ScR4MBL3D_VB_Scr1PT1NG}` |
| **Flag** | `HTB{ScR4MBL3D_VB_Scr1PT1NG}` |

## 3. Business Impact

- **Targeted malware:** The payload is designed to activate only on a specific device (fingerprinting via computer name), evading analysis on sandbox/analyst machines where it quietly exits.
- **Obfuscation evasion:** String building via arithmetic and multi-stage decoding (`base64` → `Execute`) hinders static detection and signature-based blocking.
- **Indicator:** The target computer name `HTB{ScR4MBL3D_VB_Scr1PT1NG}` can be used as a hunting indicator across endpoint telemetry.

## 4. Recommended Actions

1. **Hunt for the target:** Search endpoint logs (process creation, WMI, PowerShell) for any system with computer name matching `HTB{ScR4MBL3D_VB_Scr1PT1NG}` or its base64 `SFRCe1NjUjRNQkwzRF9WQl9TY3IxUFQxTkd9`.
2. **Block the payload:** Add the VBScript hash and the base64-encoded target string to EDR/XDR blocklists.
3. **User education:** Warn users not to run unexpected `.vbs` files received via email or downloads.
4. **Restrict script execution:** Consider disabling Windows Script Host (WSH) or restricting `.vbs` execution via AppLocker/Software Restriction Policies.

## 5. Conclusion

Static deobfuscation of the scrambled VBScript fully recovered the targeting logic and the flag without executing the payload: `HTB{ScR4MBL3D_VB_Scr1PT1NG}`.
