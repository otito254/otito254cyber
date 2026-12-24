# HTB Flag Command :  Runbook

## Challenge Overview
- **Platform**: HackTheBox
- **Category**: Web / Terminal Challenge
- **Difficulty**: Very Easy
- **Target**: `154.57.164.67:33172` (HTTP/JSON API)
- **Flag**: `HTB{D3v3l0p3r_t00l5_4r3_b35t__t0015_wh4t_d0_y0u_Th1nk??}`

## Prerequisites
- Python 3 with `requests` or raw socket
- Network access to challenge instance
- Understanding of HTTP API interactions

## Quick Start
```bash
python3 solve.py
```

## Solution Steps

### 1. Explore the Web Interface
The target runs a terminal-based game served via Flask/Werkzeug on port 33172.

### 2. Discover the API Endpoints
The frontend JavaScript reveals two key endpoints:
- `GET /api/options` :  Returns all possible commands per game step
- `POST /api/monitor` :  Processes commands and returns responses

### 3. Retrieve Available Commands
```bash
curl http://154.57.164.67:33172/api/options
```

**Response:**
```json
{
  "allPossibleCommands": {
    "1": ["HEAD NORTH", "HEAD WEST", "HEAD EAST", "HEAD SOUTH"],
    "2": ["GO DEEPER INTO THE FOREST", "FOLLOW A MYSTERIOUS PATH", "CLIMB A TREE", "TURN BACK"],
    "3": ["EXPLORE A CAVE", "CROSS A RICKETY BRIDGE", "FOLLOW A GLOWING BUTTERFLY", "SET UP CAMP"],
    "4": ["ENTER A MAGICAL PORTAL", "SWIM ACROSS A MYSTERIOUS LAKE", "FOLLOW A SINGING SQUIRREL", "BUILD A RAFT AND SAIL DOWNSTREAM"],
    "secret": ["Blip-blop, in a pickle with a hiccup! Shmiggity-shmack"]
  }
}
```

### 4. Send the Secret Command
```bash
curl -X POST http://154.57.164.67:33172/api/monitor \
  -H "Content-Type: application/json" \
  -d '{"command": "Blip-blop, in a pickle with a hiccup! Shmiggity-shmack"}'
```

**Response:**
```json
{"message": "HTB{D3v3l0p3r_t00l5_4r3_b35t__t0015_wh4t_d0_y0u_Th1nk??}"}
```

### 5. Capture the Flag
The flag is in the `message` field of the API response.

## Key Technical Insights

### API Endpoints
| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/options` | GET | Returns all possible commands for each game step |
| `/api/monitor` | POST | Processes a command and returns game response |

### Game State Machine
- Step 1: Initial choices (HEAD directions)
- Step 2: After HEAD NORTH → GO DEEPER, FOLLOW MYSTERIOUS PATH, CLIMB TREE, TURN BACK
- Step 3: After certain step 2 choices → EXPLORE CAVE, CROSS BRIDGE, FOLLOW BUTTERFLY, SET UP CAMP
- Step 4: After certain step 3 choices → ENTER PORTAL, SWIM LAKE, FOLLOW SQUIRREL, BUILD RAFT
- Secret: Special command that bypasses the game entirely

### The Trick
The `/api/options` endpoint reveals a `secret` category containing the winning command. This is the intended vulnerability/shortcut :  the frontend client expects `availableOptions['secret'].includes(currentCommand)` in its JavaScript logic, but players typically don't explore the API directly.

## Verification Checklist
- [ ] GET /api/options returns JSON with allPossibleCommands
- [ ] Response includes "secret" key with the winning command
- [ ] POST /api/monitor with secret command returns flag in message
- [ ] Flag format: HTB{...}

## Common Pitfalls
| Issue | Solution |
|-------|----------|
| Getting "What are you trying to break??" | Use commands from /api/options response |
| Missing secret option | Check the full JSON response for "secret" key |
| Wrong content-type | Must be application/json for POST |
| Timeout | Increase socket timeout or use curl |

## Files
- Solver: `solve.py`
