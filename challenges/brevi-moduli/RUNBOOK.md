# Brevi Moduli :  Operational Runbook

**Challenge:** Brevi Moduli  
**Platform:** Hack The Box (Challenges)  
**Difficulty:** Very Easy  
**Category:** Cryptography / RSA  
**Target:** 154.57.164.76:36420  
**ZIP Password:** `hackthebox`  
**Status:** Solver ready :  server instance may need restart  

---

## 1. Objective

Connect to the challenge server, factor 5 successive 220-bit RSA moduli (each a product of two 110-bit primes), submit both prime factors for each round, and recover the flag after round 5.

## 2. Challenge Mechanics

The server (`server.py`) does the following for each of 5 rounds:

1. Generates two random 110-bit primes: `pumpkin1 = getPrime(110)`, `pumpkin2 = getPrime(110)`
2. Computes `n = pumpkin1 * pumpkin2` (220-bit modulus)
3. Sends an RSA public key PEM containing `n` and `e = 65537`
4. Prompts: `enter your first pumpkin = ` → expects prime `p`
5. Prompts: `enter your second pumpkin = ` → expects prime `q`
6. Verifies both are prime and `p * q == n`
7. After all 5 rounds, prints the flag

## 3. Files

| File | Purpose |
|------|---------|
| `ecm_factor.c` | C implementation of Montgomery ECM using GMP |
| `ecm_factor` | Compiled binary |
| `solve_parallel.py` | Python solver using 4 parallel ECM processes |
| `solve.py` | Python solver using sympy's factorint (single-process) |
| `solve_c.py` | Python solver using single-process C ECM |

## 4. Step-by-Step Procedure

### Step 1 :  Download and extract

```bash
wget <challenge-zip-url>
unzip -P hackthebox <challenge.zip>
```

### Step 2 :  Compile the C ECM binary

```bash
gcc -o ecm_factor ecm_factor.c -lgmp -O2
```

Requires `libgmp-dev` (GMP library).

### Step 3 :  Connect and solve

```bash
python3 solve_parallel.py
```

The solver:
1. Connects to `154.57.164.76:36420`
2. Receives the RSA public key PEM for each round
3. Extracts the modulus `n`
4. Factors `n` using parallel Montgomery ECM (4 processes)
5. Submits both prime factors to the server
6. Repeats for 5 rounds
7. Collects the flag

### Step 4 :  Alternative: single-process solver

```bash
python3 solve.py
```

Uses sympy's `factorint` (slower, pure Python ECM).

## 5. ECM Parameters

| Attempt | B1 | Curves per Proc | Procs | Total Curves | Est. Time |
|---------|-----|-----------------|-------|-------------|-----------|
| 1 | 250,000 | 500 | 4 | 2,000 | ~17 min |
| 2 | 500,000 | 300 | 4 | 1,200 | ~15 min |
| 3 | 1,000,000 | 200 | 4 | 800 | ~13 min |

For 110-bit factors, ~2,700 curves at B1=250,000 gives ~95% success probability.

## 6. Troubleshooting

| Issue | Fix |
|-------|-----|
| Connection refused | Challenge instance may have expired :  restart from HTB web interface |
| ECM times out | Increase `curves_per_proc` or `B1` |
| Factor not found | Try larger B1 or more curves; ECM is probabilistic |
| `libgmp` not found | Install `libgmp-dev` package |

## 7. Key Artifacts

- Server: `154.57.164.76:36420`
- ZIP password: `hackthebox`
- Modulus size: 220 bits (2 × 110-bit primes)
- Public exponent: e = 65537
- Rounds: 5
