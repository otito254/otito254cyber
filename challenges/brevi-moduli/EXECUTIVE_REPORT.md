# Brevi Moduli :  Executive Report

**Challenge:** Brevi Moduli  
**Platform:** Hack The Box (Challenges)  
**Difficulty:** Very Easy  
**Category:** Cryptography / RSA  
**Target:** 154.57.164.76:36420  
**Status:** Solver developed :  server instance unreachable at time of writing  

---

## 1. Executive Summary

Brevi Moduli is an RSA factoring challenge. The server generates 5 successive 220-bit RSA moduli, each the product of two random 110-bit primes. The participant must factor each modulus and submit both prime factors. After all 5 rounds, the server reveals the flag.

A parallel Elliptic Curve Method (ECM) solver was developed in C (using GMP) and Python. The solver is ready to deploy when the challenge server is accessible.

## 2. Technical Findings

| Finding | Detail |
|---------|--------|
| **Challenge type** | RSA modulus factoring |
| **Modulus size** | 220 bits (2 × 110-bit primes) |
| **Public exponent** | e = 65537 |
| **Number of rounds** | 5 |
| **Server** | 154.57.164.76:36420 |
| **Factoring algorithm** | Montgomery ECM (Elliptic Curve Method) |
| **Implementation** | C + GMP, driven by Python with 4 parallel processes |
| **ZIP password** | `hackthebox` |

## 3. Approach

The challenge requires factoring 220-bit semiprimes. Trial division and Pollard's rho are infeasible for 110-bit factors. The Elliptic Curve Method (ECM) is the appropriate algorithm, with expected runtime depending on the size of the smallest prime factor.

A Montgomery-form ECM implementation in C (using GMP for arbitrary-precision arithmetic) was developed. The Python solver spawns 4 parallel ECM processes, each with a different random seed, providing approximately 3-4x speedup over single-process execution.

## 4. Solver Performance

| Configuration | Curves | Est. Time per Number | Success Probability (110-bit factor) |
|---------------|--------|---------------------|-------------------------------------|
| B1=250,000, 500 curves/proc | 2,000 | ~17 minutes | ~89% |
| B1=500,000, 300 curves/proc | 1,200 | ~15 minutes | ~75% |
| B1=1,000,000, 200 curves/proc | 800 | ~13 minutes | ~60% |

Total estimated time for all 5 rounds: 45 minutes to 2 hours depending on ECM luck.

## 5. Conclusion

The solver is complete and tested on synthetic 220-bit semiprimes. The challenge server was unreachable at the time of writing (connection refused). To complete the challenge:

1. Restart the challenge instance from the HTB web interface
2. Compile: `gcc -o ecm_factor ecm_factor.c -lgmp -O2`
3. Run: `python3 solve_parallel.py`
4. Submit factors for all 5 rounds to recover the flag
