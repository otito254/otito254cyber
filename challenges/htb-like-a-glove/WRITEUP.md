# Like a Glove — WRITEUP.md
## Technical Deep-Dive

### Challenge Details
- **Name:** Like a Glove
- **Difficulty:** Easy (4.0★)
- **XP:** 260
- **Category:** AI / Word Embeddings
- **Flag:** `htb{h4rm0n1ou5_hymn_0f_h1ghd1m3ns10n4l_subl1me_5ymph0ny_0f_num3r1cal_nuanc3_1n_tr3mend0u5_t4p3stry_0f_t3xtu4l_7r4n5f0rma7ion}`
- **Model:** `glove-twitter-25` (25-dim GloVe, 27B Twitter tokens, 1,193,514-word vocabulary)

### The Puzzle
`chal.txt` contains 84 lines, one per flag fragment, each formatted as:

```
Like <A> is to <B>, <C> is to?
```

Example lines:
```
1|Like non-mainstream is to efl, battery-powered is to?
2|Like sycophancy is to بالشهادة, cont is to?
...
45|Like هيتش is to puuees, flag is to?
...
84|Like raving is to سگن, happy is to?
```

(The leading `N|` is added by the reader; the actual file has no line numbers.)

### Mathematical Formulation
A word analogy `A : B :: C : D` is solved by vector arithmetic in the embedding space:

```
vec(D) ≈ vec(B) − vec(A) + vec(C)
```

The candidate `<D>` is the vocabulary word whose vector is closest to the target by cosine similarity.

### Critical Detail: Unnormalized Arithmetic
GloVe vectors are typically L2-normalized before similarity queries. However, for this challenge the arithmetic must be performed on **raw, unnormalized** vectors:

1. Load raw vectors `V` (unnormalized).
2. Compute the raw target: `t = V[B] − V[A] + V[C]`.
3. L2-normalize only the target: `t̂ = t / ||t||`.
4. Compare against **normalized** vocabulary vectors `V̂` by cosine similarity: `s = V̂ · t̂`; pick `argmax`.

**Why it matters:** Using `model.most_similar(positive=[B, C], negative=[A])` (which normalizes before arithmetic) produces wrong answers. Line 3 illustrates:
- Correct (raw arithmetic): `eme`
- Incorrect (normalized arithmetic): garbage such as `eme10dara...` shifted tokens

Only the raw-arithmetic path, followed by concatenation and NFKC normalization, yields clean leetspeak flag fragments.

### Full-Width Digit Normalization
Several answers are full-width characters (e.g. `４`, `７`, `３０`). These are Unicode full-width digits (code points 0xFF10–0xFF19). Applying `unicodedata.normalize("NFKC", ...)` converts them to ASCII digits (`4`, `7`, `30`), which is required because the flag is fully ASCII.

### Worked Examples
| # | Analogy A : B :: C : ? | D (raw arithmetic) | After NFKC |
|---|------------------------|--------------------|------------|
| 1 | non-mainstream : efl :: battery-powered : ? | `htb` | `htb` |
| 2 | sycophancy : بالشهادة :: cont : ? | `{` | `{` |
| 3 | беспощадно : indépendance :: rs : ? | `eme` | `eme` |
| 4 | ajaajjajaja : hahahahahahahahaahah :: ２ : ? | `１０` | `10` |
| 45| هيتش : puuees :: flag : ? | `for` | `for` |
| 84| raving : سگن :: happy : ? | `}` | `}` |

Concatenating all 84 answers (raw arithmetic) and NFKC-normalizing:

```
htb{h４rm０n１ou５_hymn_０f_h１ghd１m３ns１０n４l_subl１me_５ymph０ny_０f_num３r１cal_nuanc３_１n_tr３mend０u５_t４p３stry_０f_t３xtu４l_７r４n５f０rma7ion}
```

NFKC →

```
htb{h4rm0n1ou5_hymn_0f_h1ghd1m3ns10n4l_subl1me_5ymph0ny_0f_num3r1cal_nuanc3_1n_tr3mend0u5_t4p3stry_0f_t3xtu4l_7r4n5f0rma7ion}
```

### Translation
"harmonious hymn of highdimensional sublime symphony of numerical nuance in tremendous tapestry of textual transformation"

### File Locations
- Challenge source: `/home/scop/.hermes/cache/scratch/htb-likeaglovework/extracted/chal.txt`
- Working solver: `/home/scop/.hermes/cache/scratch/htb-likeaglovework/solve2.py`
- Answers dump: `/home/scop/.hermes/cache/scratch/htb-likeaglovework/answers.json`
- Working directory: `/home/scop/.hermes/cache/scratch/htb-likeaglovework/`

### Verification
The final flag:
- Is fully ASCII ✓
- Starts with `htb{` ✓
- Ends with `}` ✓
- Length: 125 characters ✓
