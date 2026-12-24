# Like a Glove :  POC.md
## Proof of Concept

### Flag
`htb{h4rm0n1ou5_hymn_0f_h1ghd1m3ns10n4l_subl1me_5ymph0ny_0f_num3r1cal_nuanc3_1n_tr3mend0u5_t4p3stry_0f_t3xtu4l_7r4n5f0rma7ion}`

### Working Exploit / Solver

**File:** `/home/scop/.hermes/cache/scratch/htb-likeaglovework/solve2.py`

```python
"""
Like a Glove :  HTB challenge solver.

Solves 84 word analogies of the form "Like A is to B, C is to?" using the
glove-twitter-25 embedding model.

Critical detail:
  - Perform the analogy arithmetic vec(B) - vec(A) + vec(C) on RAW, unnormalized vectors.
  - L2-normalize ONLY the resulting target before the nearest-neighbor search.
  - Search by cosine similarity against NORMALIZED vocab vectors.
  - Do NOT use model.most_similar(positive=[B,C], negative=[A]) directly: it
    normalizes before arithmetic and returns wrong answers.

After solving all 84 lines, concatenate answers and apply NFKC normalization
to convert full-width digits (e.g. 4 -> 4) into plain ASCII -> the flag.
"""

import re
import unicodedata

import numpy as np
import gensim.downloader as api

CHAL = "/home/scop/.hermes/cache/scratch/htb-likeaglovework/extracted/chal.txt"


def main():
    m = api.load("glove-twitter-25")          # downloads ~105 MB on first run
    vocab = m.index_to_key
    V = m.vectors                              # raw (unnormalized) vectors
    word2idx = {w: i for i, w in enumerate(vocab)}

    # Normalized vocab vectors for cosine nearest-neighbor search.
    norms = np.linalg.norm(V, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    Vn = V / norms

    lines = open(CHAL, encoding="utf-8").read().splitlines()

    def solve(A, B, C):
        ia, ib, ic = word2idx[A], word2idx[B], word2idx[C]
        # RAW arithmetic on unnormalized vectors (this is the key step).
        target = V[ib] - V[ia] + V[ic]
        target = target / np.linalg.norm(target)          # normalize for cosine
        sims = Vn @ target                                 # cosine vs all vocab
        best = int(np.argmax(sims))
        return vocab[best], float(sims[best])

    answers = []
    for idx, ln in enumerate(lines, start=1):
        ln = ln.strip()
        if not ln:
            continue
        m2 = re.match(r"Like (.+) is to (.+), (.+) is to\?", ln)
        if not m2:
            print(f"UNPARSED line {idx}: {ln}")
            continue
        A, B, C = m2.group(1).strip(), m2.group(2).strip(), m2.group(3).strip()
        if A not in word2idx or B not in word2idx or C not in word2idx:
            print(f"OOV line {idx}: {A} {B} {C}")
            answers.append("")
            continue
        D, score = solve(A, B, C)
        answers.append(D)
        print(f"{idx:02d} | {A:25s} : {B:35s} : {C:25s} => {D:30s} (cos={score:.4f})")

    raw = "".join(answers)
    flag = unicodedata.normalize("NFKC", raw)

    print("\n=== RAW concatenation ===")
    print(raw)
    print("\n=== NFKC normalized (FLAG) ===")
    print(flag)
    print("\nLength:", len(flag))
    print("Starts with htb{:", flag.startswith("htb{"))
    print("Is ASCII:", all(ord(c) < 128 for c in flag))


if __name__ == "__main__":
    main()
```

### How to Run

```bash
# 1. Extract the challenge zip (password: hackthebox)
unzip -o -P hackthebox /home/scop/Downloads/a12c739d-9ede-40c5-a4a1-3d79833cab7d.zip -d extracted

# 2. Build venv and install gensim
python3 -m venv venv
./venv/bin/pip install --quiet gensim smart-open

# 3. Run the solver (downloads glove-twitter-25 on first run)
./venv/bin/python solve2.py
```

### Expected Output (tail)
```
=== NFKC normalized (FLAG) ===
htb{h4rm0n1ou5_hymn_0f_h1ghd1m3ns10n4l_subl1me_5ymph0ny_0f_num3r1cal_nuanc3_1n_tr3mend0u5_t4p3stry_0f_t3xtu4l_7r4n5f0rma7ion}

Length: 125
Starts with htb{: True
Is ASCII: True
```

### Why the Naïve Approach Fails
Calling `m.most_similar(positive=[B, C], negative=[A])` normalizes vectors **before** the subtraction/addition, shifting the target away from the true analogy solution. That path yields garbage such as `eme10dara0n1ou(****mrn...`. Manual raw-vector arithmetic (as implemented above) is required, then NFKC normalization to strip full-width digits. This matches published solutions for this challenge.
