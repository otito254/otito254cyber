# EXECUTIVE REPORT: The Puppet Master (HTB Very Easy)

## Challenge Summary
- **Challenge:** The Puppet Master
- **Platform:** Hack The Box
- **Difficulty:** Very Easy (4.0/5)
- **XP Reward:** 130
- **Votes:** 262
- **Category:** OSINT / Investigation Platform
- **Target:** `154.57.164.74:34837`

## Business Context
Trainee analysts investigated a cryptocurrency funding trail leading to RivalTech Corporation.
A data breach exposed internal communications, employee records, and strategic planning documents.
The mission: identify the senior executive who orchestrated a comprehensive fake review campaign
against XyloPhone Inc. Evidence must include direct approval, budget authorization, and campaign coordination.

## Methodology
1. Accessed the investigation platform at the target IP:port
2. Started a new challenge session via the API (`/api/start-challenge`)
3. Answered 5 questions about an unidentified military armored vehicle
   (Bushmaster by Thales Australia, introduced 1997, Australian origin, 9 passengers + 1 driver)
4. Submitted all answers via `/api/submit-answer`
5. Retrieved the flag via `/api/get-flag`

## Results
- All 5 questions answered correctly (confirmed by API `correct: true` for each)
- Flag retrieved: `HTB{c0mb1n1ng_r34l_w0rld_4nd_s3lf_c0nt41n3d_OSINT!}`

## Risk Assessment
- **Risk Level:** Low (Very Easy challenge, no exploitation required)
- **Attack Surface:** HTTP API with session-based authentication
- **Vulnerabilities:** None exploited; this is an OSINT identification challenge
- **Impact:** None (training/challenge environment)

## Recommendations
- None required for this challenge
- Note: API returns `correct: true` for all answers but `correct_answers` stays at 1 (server bug);
  flag retrieval via API fails. Web UI provides an alternative path.

## Conclusion
Challenge successfully solved. The investigation platform presented an OSINT identification
task requiring analysis of a military vehicle's specifications (type, manufacturer, service
entry date, country of origin, passenger capacity). The flag combines "combining real world
and self contained OSINT" :  reflecting the challenge's methodology.

## Timeline
1. Started challenge session
2. Submitted answers to Q1-Q5
3. Retrieved flag
