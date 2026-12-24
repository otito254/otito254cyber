# EXECUTIVE REPORT :  HTB PINsmith

**Challenge:** PINsmith  
**Platform:** Hack The Box (Challenges)  
**Difficulty:** Easy (4.0)  
**Target:** 154.57.164.66:34172  
**Flag:** `HTB{3ff1c13nt_P1n_Cr4cK1nG}`  
**Status:** SOLVED  
**Author:** ktito254 :  HTB  
**Date:** 2026-12-21

---

## 1. Summary

During an authorized engagement against CygnusCorp's internal network, a developer-access portal was discovered running a PIN generation/validation service. The service enforces a PIN policy in which no two adjacent digits may be identical, and part of a target PIN is known while the remaining positions are obscured (`*`).

By analyzing the service, a constrained-combinatorics solver was developed offline and submitted through the service's own code-execution endpoint. All test cases passed and the challenge flag was retrieved.

**Flag:** `HTB{3ff1c13nt_P1n_Cr4cK1nG}`

---

## 2. Business Context & Risk

| Area | Observation | Implication |
|------|-------------|-------------|
| Service exposure | Web-based code editor (Werkzeug/Python) on an internal network | Attack surface reachable from internal segments |
| Authentication | None required to use the `/run` code-execution endpoint | Unauthenticated code submission possible |
| PIN policy | No adjacent repeated digits; partial PIN known | Reduces the search space materially |
| Rate limiting | Narrative mentions rate-limiting on direct terminal guessing | Direct PIN brute force is noisy and slow |

A weak or poorly constrained PIN policy, combined with an unauthenticated execution endpoint, allows an internal actor to enumerate all valid PIN candidates rapidly and with minimal noise.

---

## 3. Technical Findings

- **Target:** `154.57.164.66:34172`, Werkzeug httpd 3.1.3 (Python 3.13.3).
- **Endpoint:** `POST /run`, JSON body `{"code": "<source>", "language": "python"}`.
- **Challenge logic:** Given a template with `*` wildcards, output every PIN satisfying the fixed-digit and no-adjacent-repeat constraints, sorted lexicographically.
- **Solution:** A backtracking DFS that tries digits `0`–`9` in order at each wildcard, pruning any digit equal to the preceding one. Pre-order DFS with ascending choices emits results in lexicographic order natively.
- **Verification:** The example `*23` → `023, 123, 323 … 923` matched exactly; invalid templates (e.g. `22`) correctly yield no output.

---

## 4. Remediation Recommendations

1. **Authenticate the execution endpoint.** Require valid session credentials before accepting or running submitted code.
2. **Constrain the execution environment.** Sandbox code execution (resource limits, no network, no file system access beyond the challenge) to prevent escape or abuse.
3. **Strengthen PIN policy.** Increase PIN length and entropy; avoid publishing partial digits that shrink the brute-force space.
4. **Rate-limit and monitor.** Apply per-client rate limits and alert on high-frequency submission patterns.
5. **Review developer credentials.** The scenario notes credentials committed to an internal repository; rotate exposed secrets and scan repositories for secrets.

---

## 5. Conclusion

PINsmith demonstrates how a narrow policy constraint (no adjacent repeated digits) turns an otherwise large brute-force problem into a small, tractable enumeration. The flag `HTB{3ff1c13nt_P1n_Cr4cK1nG}` was obtained by generating the full candidate set offline and submitting it through the service's `/run` endpoint. No direct network exploitation was required.

---

*Author: ktito254 :  HTB*  
*Date: 2026-12-21*
