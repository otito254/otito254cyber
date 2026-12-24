# Executive Report: HTB Ether Tag Challenge Resolution

## Summary
Successfully solved the **Ether Tag** ICS/OT security challenge on Hack The Box, obtaining the flag `HTB{3th3rn3t1p_pwn3d}` by reading a named tag (`FLAG`) from a simulated Allen-Bradley PLC over the EtherNet/IP protocol.

## Challenge Context
- **Category**: ICS / OT Security
- **Difficulty**: Very Easy
- **Target**: TCP service on `154.57.164.72:31060`
- **Platform**: Hack The Box

## Problem Statement
An EtherNet/IP controller (PLC) was deployed on the network. The goal is to connect to the device and retrieve the value of the `FLAG` tag stored as a memory variable.

## Solution Approach
1. **Tool Selection** :  Identified that standard networking tools won't work; selected `pylogix` for Allen-Bradley PLC communication
2. **Target Connection** :  Connected to the PLC at port 31060 (non-standard EtherNet/IP port)
3. **Tag Read** :  Read the `FLAG` tag with 50 elements (SINT array)
4. **Data Decoding** :  Decoded the integer array as ASCII characters to recover the flag

## Technical Implementation

### EtherNet/IP Overview
- EtherNet/IP is an industrial protocol by Rockwell Automation, standardized by ODVA
- Uses standard TCP/IP infrastructure (port 44818 default, 31060 in this challenge)
- CIP (Common Industrial Protocol) defines the object-oriented data model
- Tags are named variables mapped to memory locations (unlike Modbus's raw addresses)

### Read Operation
```python
from pylogix import PLC

comm = PLC()
comm.IPAddress = '154.57.164.72'
comm.Port = 31060

result = comm.Read('FLAG', 50)
# result.Status == 'Success'
# result.Value == [72, 84, 66, 123, ...]
```

### Data Structure
- **FLAG** is a `SINT[50]` array (50 × 8-bit signed integers)
- Stored as ASCII: `72='H'`, `84='T'`, `66='B'`, `123='{'`, ...
- Null bytes (`0`) pad the array after the string ends

### Decoding
```python
flag = ''.join([chr(byte) for byte in data if byte != 0])
# HTB{3th3rn3t1p_pwn3d}
```

## Security Implications
1. **OT devices are network-accessible** :  PLCs listening on TCP ports can be reached from any networked host
2. **No authentication by default** :  Many PLCs accept CIP read/write commands without credentials
3. **Tags are self-documenting** :  Named tags reveal industrial process structure without documentation
4. **Plaintext communication** :  EtherNet/IP traffic is unencrypted; all operations are visible on the wire
5. **Zero trust for OT** :  OT networks should not be trusted by default; segmentation is critical

## Key Learnings
1. EtherNet/IP ≠ "Ethernet Internet Protocol" :  IP stands for Industrial Protocol
2. CIP uses an object-oriented model; tags are symbolic names for memory locations
3. PLCs store strings as SINT/INT arrays of ASCII values, not native strings
4. Reading without a count returns only element 0 :  always specify array length
5. pylogix abstracts CIP message construction while exposing tag-level operations

## Execution Results
```
[*] Connecting to PLC...
[+] Raw SINT array: [72, 84, 66, 123, 51, 116, 104, 51, 114, 110, 51, 116, 49, 112, 95, 112, 119, 110, 51, 100, 125, 0, ...]
[+] Decoded flag: HTB{3th3rn3t1p_pwn3d}
```

## Artifacts
- Exploit: `exploit.py`
- Documentation: RUNBOOK.md, WRITEUP.md, POC.md

## Recommendation
For OT/ICS challenges:
1. Identify the protocol (EtherNet/IP, Modbus, S7, etc.)
2. Select the appropriate library (pylogix, pycomm3, pymodbus, etc.)
3. Enumerate available tags to discover interesting variables
4. Read and decode data based on the data type (SINT array = ASCII, INT = decimal, etc.)

## Flag
`HTB{3th3rn3t1p_pwn3d}`
