# The Suspicious Domain :  Executive Report

**Challenge:** The Suspicious Domain  
**Platform:** Hack The Box (Challenges)  
**Difficulty:** Very Easy  
**Target:** `154.57.164.74:35188`  
**Flag:** `HTB{alexmorgantempmailcom_20240120_morgantechreviewsllc}`  
**Status:** Completed :  Flag captured

---

## 1. Executive Summary

The domain `alexmorgan-reviews.net` :  linked to the earlier `TechReviewer2024` astroturfing campaign :  was investigated via its WHOIS registration record. The domain is registered to **Alex Morgan** of **Morgan Tech Reviews LLC**, using a disposable **TempMail** address (`alex.morgan@tempmail.com`) and a San Jose, California address. WHOIS privacy is disabled, exposing full registrant contact details. The domain was created **2024-01-20**, is locked with `clientTransferProhibited`, and is hosted on GitHub Pages infrastructure. The associated review site pans **TechFlow** products while promoting competitor CloudSync Enterprise, confirming a coordinated competitor-driven review manipulation campaign.

## 2. Key Findings

| Finding | Detail |
|---------|--------|
| **Registrant** | Alex Morgan, Morgan Tech Reviews LLC |
| **Email** | alex.morgan@tempmail.com (disposable TempMail service) |
| **Phone** | +1-408-555-0987 |
| **Address** | 1247 Silicon Valley Blvd, Suite 200, San Jose, CA 95110, US |
| **Created** | 2024-01-20 |
| **Registrar** | NetRegistry Solutions Inc. (IANA 1659) |
| **Domain status** | clientTransferProhibited |
| **WHOIS privacy** | Disabled (full contact exposed) |
| **Hosting** | GitHub Pages (4 IPs: 185.199.108/109/110/111.153) |
| **Targeted company** | TechFlow (negative reviews on TechFlow Pro X1, TechFlow Analytics Suite) |
| **Promoted competitor** | CloudSync Enterprise (5/5 review) |

## 3. Business Impact

- **Review manipulation:** Fabricated negative reviews targeting TechFlow products, paired with inflated praise for a competitor, distort market perception and harm a specific vendor.
- **Actor infrastructure:** Use of disposable email, a fabricated LLC, and GitHub Pages hosting indicates low-cost, rapidly deployable campaign infrastructure that can be recreated across domains (alexmorgan-reviews.com, alex-morgan.net share analytics ID G-TECHFLOW4472891).
- **Attribution pivot:** Registrant name, phone, email, and address provide concrete pivots for linking additional domains and social profiles to the same actor.

## 4. Recommended Actions

1. **Preserve evidence:** Archive WHOIS records, DNS data, and the review site content before modification.
2. **Notify the targeted vendor:** Alert TechFlow to the manipulated reviews and request platform takedown of false content.
3. **Expand the domain cluster:** Pivot on the shared Google Analytics ID (G-TECHFLOW4472891), registrant email, and nameservers to identify sibling domains in the campaign.
4. **Monitor registrant:** Track Alex Morgan / Morgan Tech Reviews LLC across new domain registrations and social profiles.

## 5. Conclusion

WHOIS analysis fully exposed the registrant behind `alexmorgan-reviews.net` and confirmed its role in a coordinated review-manipulation campaign targeting TechFlow. All nine questions were answered and the flag captured: `HTB{alexmorgantempmailcom_20240120_morgantechreviewsllc}`.
