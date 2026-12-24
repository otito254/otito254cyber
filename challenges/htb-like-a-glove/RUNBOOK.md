# Like a Glove — RUNBOOK.md
## Operational Guide

### Challenge Overview
- **Challenge:** Like a Glove (Easy, 4.0★, 260 XP)
- **Category:** AI / Word Embeddings
- **Flag:** `htb{h4rm0n1ou5_hymn_0f_h1ghd1m3ns10n4l_subl1me_5ymph0ny_0f_num3r1cal_nuanc3_1n_tr3mend0u5_t4p3stry_0f_t3xtu4l_7r4n5f0rma7ion}`
- **Zip password:** `hackthebox`
- **Embedding model:** `glove-twitter-25` (25-dim GloVe, 27B Twitter tokens, ~1.19M vocab)

### Challenge Description
Two AIs are speaking in metaphors we cannot understand. Each line of `chal.txt` is a word analogy:

```
Like <A> is to <B>, <C> is to?
```

The task: for every line, find `<D>` such that `A : B :: C : D` using the `glove-twitter-25` embedding model. Concatenating all 84 answers yields the flag (leetspeak-encoded, full-width digits present). The flag is fully ASCII and starts with `htb{`.

### Attack Strategy
Word-analogy vector arithmetic: if `A : B :: C : D`, then in embedding space

```
vec(D) ≈ vec(B) − vec(A) + vec(C)
```

**Critical implementation detail (this is what makes or breaks the solve):**
- Perform the arithmetic `vec(B) − vec(A) + vec(C)` on **raw, unnormalized** GloVe vectors.
- Normalize only the resulting target vector before the nearest-neighbor search.
- Search by **cosine similarity** against **normalized** vocabulary vectors.
- Do NOT use `model.most_similar(positive=[B, C], negative=[A])` directly: gensim normalizes vectors *before* the arithmetic, which shifts the target and returns wrong answers.

After solving all 84 analogies, concatenate the answers and apply `unicodedata.normalize("NFKC", ...)` to convert full-width digits (e.g. ４ → 4, ７ → 7) into plain ASCII. The result is the flag.

### File Locations
- Challenge source: `/home/scop/.hermes/cache/scratch/htb-likeaglovework/extracted/chal.txt`
- Zip: `/home/scop/Downloads/a12c739d-9ede-40c5-a4a1-3d79833cab7d.zip`
- Solver: `/home/scop/.hermes/cache/scratch/htb-likeaglovework/solve2.py`
- Answers dump: `/home/scop/.hermes/cache/scratch/htb-likeaglovework/answers.json`
- Working directory: `/home/scop/.hermes/cache/scratch/htb-likeaglovework/`
- Python venv: `/home/scop/.hermes/cache/scratch/htb-likeaglovework/venv/` (gensim 4.4.0, numpy, scipy)

### Step-by-Step Execution

1. **Extract the challenge zip** (password: `hackthebox`):
   ```bash
   mkdir -p htb-likeaglovework && cd htb-likeaglovework
   unzip -o -P hackthebox /home/scop/Downloads/a12c739d-9ede-40c5-a4a1-3d79833cab7d.zip -d extracted
   ```

2. **Create a venv and install gensim** (system Python is externally managed):
   ```bash
   python3 -m venv venv
   ./venv/bin/pip install --quiet gensim smart-open
   ```

3. **Run the solver** (downloads `glove-twitter-25` ~105 MB on first run):
   ```bash
   ./venv/bin/python solve2.py
   ```
   Output shows both `raw_arith` (correct) and `norm_arith` (incorrect) modes. The `raw_arith` NFKC-concatenated output is the flag.

4. **Verify the flag** — it must be fully ASCII and start with `htb{`:
   ```
   htb{h4rm0n1ou5_hymn_0f_h1ghd1m3ns10n4l_subl1me_5ymph0ny_0f_num3r1cal_nuanc3_1n_tr3mend0u5_t4p3stry_0f_t3xtu4l_7r4n5f0rma7ion}
   ```

### Notes / Pitfalls
- Using gensim's `KeyedVectors.most_similar` with `positive/negative` applies normalization before arithmetic → produces garbage (e.g. line 3 returns `eme` instead of `h4rm...`). Always do raw-vector arithmetic manually.
- The challenge answers contain full-width digits and non-ASCII tokens; NFKC normalization is required to reach pure ASCII.
- All 84 lines are in-vocabulary for `glove-twitter-25`; no OOV handling is needed.
