# Executive Report: HTB Flag Command Challenge Resolution

## Summary
Successfully solved the **Flag Command** web challenge on Hack The Box, obtaining the flag `HTB{D3v3l0p3r_t00l5_4r3_b35t__t0015_wh4t_d0_y0u_Th1nk??}` by discovering and exploiting a hidden "secret" command through the challenge's API endpoint.

## Challenge Context
- **Category**: Web / Terminal Challenge
- **Difficulty**: Very Easy
- **Target**: HTTP service on `154.57.164.67:33172`
- **Platform**: Hack The Box

## Problem Statement
A terminal-based game challenges players to navigate a whimsical forest maze by selecting from options. The game logic is client-side (JavaScript), but the server exposes additional API endpoints that reveal more than the intended game interface. The goal is to find the correct command that unlocks the flag.

## Solution Approach
1. **Recon** :  Probed the web application and discovered two API endpoints (`/api/options`, `/api/monitor`)
2. **Information Disclosure** :  The `/api/options` endpoint returned a JSON structure including a hidden `secret` command category
3. **Exploitation** :  Submitted the secret command via the `/api/monitor` POST endpoint
4. **Flag Capture** :  Received the flag in the API response

## Technical Implementation

### API Endpoints Discovered
| Endpoint | Method | Function |
|----------|--------|----------|
| `/api/options` | GET | Returns all possible commands per game step, including secret |
| `/api/monitor` | POST | Processes commands and returns game responses |

### Key Findings
1. **Information Disclosure**: The `/api/options` endpoint reveals all possible commands, including a secret category
2. **Client-Server Disconnect**: The game logic is client-side (JavaScript), but the server validates commands server-side
3. **Hidden Path**: The secret command "Blip-blop, in a pickle with a hiccup! Shmiggity-shmack" bypasses the game logic entirely

### Execution
```
GET /api/options → JSON with allPossibleCommands including secret
POST /api/monitor {command: "Blip-blop, in a pickle with a hiccup! Shmiggity-shmack"}
→ Response: {"message": "HTB{D3v3l0p3r_t00l5_4r3_b35t__t0015_wh4t_d0_y0u_Th1nk??}"}
```

## Security Implications
1. **Information Disclosure**: API endpoints may expose data not intended for users
2. **Hidden Functionality**: Client-side JavaScript references "secret" options that the server also validates
3. **API Abuse**: The API can be queried directly without going through the intended UI flow

## Key Learnings
1. Always explore all API endpoints, not just the UI
2. JavaScript source reveals server-side logic and potential hidden paths
3. Game/challenge logic may have backdoors or shortcuts accessible via API
4. JSON APIs can leak more information than intended

## Operational Impact
- Demonstrated ability to conduct API reconnaissance on web applications
- Validated understanding of client-server communication in game/challenge applications
- Established foundation for more complex web exploitation challenges

## Artifacts
- Solver: `solve.py`
- Documentation: RUNBOOK.md, WRITEUP.md, POC.md

## Recommendation
For future challenges, systematically enumerate all API endpoints and examine JavaScript source for hidden logic paths.

## Flag
`HTB{D3v3l0p3r_t00l5_4r3_b35t__t0015_wh4t_d0_y0u_Th1nk??}`
