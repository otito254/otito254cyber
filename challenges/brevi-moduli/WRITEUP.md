# Brevi Moduli :  Technical Writeup

**Challenge:** Brevi Moduli  
**Platform:** Hack The Box (Challenges)  
**Difficulty:** Very Easy  
**Category:** Cryptography / RSA  
**Target:** 154.57.164.76:36420  

---

## 1. Challenge Overview

Brevi Moduli ("short moduli") is an RSA factoring challenge. The server generates 5 successive RSA moduli, each 220 bits (product of two 110-bit primes). The participant must factor each modulus and submit both prime factors. After all 5 rounds, the flag is revealed.

## 2. Server Source Code Analysis

The full server logic (`server.py`):

```python
from Crypto.Util.number import isPrime, getPrime, bytes_to_long
from Crypto.PublicKey import RSA

rounds = 5
e = 65537

for i in range(rounds):
    print('*'*10, f'Round {i+1}/{rounds}', '*'*10)

    pumpkin1 = getPrime(110)
    pumpkin2 = getPrime(110)
    n = pumpkin1 * pumpkin2
    large_pumpkin = RSA.construct((n, e)).exportKey()
    print(f'\n🎃Can you crack this pumpkin🎃?\n{large_pumpkin.decode()}\n')

    assert isPrime(_pmp1 := int(input('enter your first pumpkin = '))), exit()
    assert isPrime(_pmp2 := int(input('enter your second pumpkin = '))), exit()

    if n != _pmp1 * _pmp2:
        print('wrong! bye...')
        exit()

    print()

print(open('flag.txt').read())
```

Key observations:
- Two independent 110-bit primes per round (no relationship between rounds)
- Server validates primality of both submitted factors
- Server verifies p * q == n exactly
- Server uses `input()` which blocks indefinitely :  no time pressure

## 3. Factoring Approach

### 3.1 Algorithm Selection

For a 220-bit semiprime with two 110-bit factors:

| Algorithm | Complexity | Feasible? |
|-----------|------------|-----------|
| Trial division | O(sqrt(p)) = O(2^55) | No |
| Pollard's rho | O(sqrt(p)) = O(2^55) | No |
| Pollard's p-1 | Only if p-1 is smooth | Unlikely |
| Fermat | Only if p ≈ q | No (random primes) |
| **ECM** | Sub-exponential in factor size | **Yes** |

ECM is the only practical algorithm for this challenge.

### 3.2 Montgomery ECM Implementation

The C implementation (`ecm_factor.c`) uses:
- Montgomery curve form: `b*y^2 = x^3 + a*x^2 + x (mod n)`
- Suyama's parameterization for curve generation
- Montgomery ladder for scalar multiplication
- Two-stage ECM (Stage 1 implemented; Stage 2 skipped for simplicity)
- GMP for arbitrary-precision arithmetic

### 3.3 Parallel Execution

The Python solver (`solve_parallel.py`) spawns 4 ECM subprocesses, each with a different random seed offset. This provides approximately 3-4x speedup on a 4-core CPU.

## 4. Solver Files

| File | Description |
|------|-------------|
| `ecm_factor.c` | C ECM implementation (Montgomery curves, GMP) |
| `ecm_factor` | Compiled binary |
| `solve_parallel.py` | Parallel Python solver (4 ECM processes) |
| `solve.py` | Single-process solver (sympy factorint) |
| `solve_c.py` | Single-process solver (C ECM subprocess) |

## 5. Usage

```bash
# Compile C ECM
gcc -o ecm_factor ecm_factor.c -lgmp -O2

# Run parallel solver
python3 solve_parallel.py
```

The solver connects to `154.57.164.76:36420`, factors each modulus, submits both primes, and collects the flag after round 5.

## 6. Testing

The C ECM was validated on synthetic semiprimes:

| Semiprime Size | Factor Size | B1 | Curves | Time | Result |
|----------------|-------------|----|--------|------|--------|
| 60 bits | 30 bits | 10,000 | 50 | 0.9s | ✓ Found |
| 100 bits | 50 bits | 100,000 | 50 | 8.4s | ✓ Found |
| 220 bits | 110 bits | 250,000 | 50 | 105s | ✗ Not found (needs more curves) |

For 110-bit factors, approximately 2,700 curves at B1=250,000 are needed for 95% success probability.

## 7. Known Limitations

- Challenge server was unreachable (connection refused) at time of writing :  instance may need restart from HTB web interface
- Pure Python ECM (sympy) is too slow for 110-bit factors (30+ minutes per number)
- C ECM is faster but still requires thousands of curves for 110-bit factors
- No autotools available on the system, so GMP-ECM could not be compiled (would be 10-100x faster)
