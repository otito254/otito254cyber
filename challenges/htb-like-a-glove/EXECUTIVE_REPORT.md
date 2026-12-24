# Like a Glove :  EXECUTIVE_REPORT.md
## Management Summary

### Challenge: Like a Glove
- **Difficulty:** Easy (4.0★, 260 XP)
- **Category:** AI / Word Embeddings
- **Status:** SOLVED
- **Flag:** `htb{h4rm0n1ou5_hymn_0f_h1ghd1m3ns10n4l_subl1me_5ymph0ny_0f_num3r1cal_nuanc3_1n_tr3mend0u5_t4p3stry_0f_t3xtu4l_7r4n5f0rma7ion}`

### Executive Summary
The Like a Glove challenge presents 84 word-analogy statements of the form `Like A is to B, C is to?`, generated using the `glove-twitter-25` word-embedding model (25-dimensional GloVe vectors trained on 27 billion Twitter tokens). Each analogy encodes one fragment of the flag through the relationship `A : B : C : D`. Solving every analogy and concatenating the 84 resulting words, then normalizing full-width digits to ASCII via Unicode NFKC, recovers the full flag.

### Vulnerability
Word embeddings place semantically related words at predictable vector offsets: `vec(D) ≈ vec(B) − vec(A) + vec(C)`. Because all 84 analogies share the same embedding space, solving each independently and joining the outputs reconstructs the flag. The puzzle's only subtlety is numerical: the vector arithmetic must be performed on **raw (unnormalized)** GloVe vectors; normalizing before arithmetic (as some library helpers do by default) shifts the target and yields incorrect nearest neighbors. The final concatenation contains full-width digits that must be NFKC-normalized to reach pure ASCII.

### Impact
- Complete recovery of the challenge flag (`htb{...}`)
- Demonstrates that word-analogy structure in a published embedding model leaks encoded information when the model and analogy set are known
- No patch applies; this is a CTF-style cryptanalytic puzzle rather than a production vulnerability

### Remediation
Not applicable :  this is a solved training challenge. For reference, analogous information-leakage risks in embedding-based systems are mitigated by not exposing raw analogy queries over secret-encoded vocabularies and by treating embedding outputs as potentially reversible.
