# Parity Post

[Study website](https://harsh23kashyap.github.io/parity-post/)

A short-block two-deletion recovery experiment related to [Improved Interactive Protocol for Synchronizing From Deletions](https://arxiv.org/abs/2512.06606v1), by Haolun (Michael) Ni, Lev Tauz, Ryan Gabrys and Lara Dolecek (2025).

**Fewer bits can still mean more time.** Across 96 fixed fixtures, incremental parity uses 3,045 bits versus 4,656 for the full vector, including feedback. Both recover every block exactly. The incremental arm averages 3.875 exchanges instead of one. At 1 kbit/s and 50 ms RTT, the sequential-link model is slower on all 96 cases.

This is an application and round-accounting extension using existing parity definitions, not a new deletion code or a replication of the full pivot/splitting/cleanup pipeline. The decoder enumerates possible parents and is deliberately expensive; it is not the linear-time decoder in the coding paper. Known block length, exactly two deletions and a noiseless parity link are required.

## Reproduce

Python 3.12, standard library only:

```
python preflight.py
python check.py
python check_counterexample.py
python study.py --out repeat
python check.py repeat/cases.json
python check_repeat.py
python analyse.py
python check_projection.py
node --check site/app.mjs
python scripts/build_site.py
python -m http.server 8000 --directory _site
```

The repeat gate compares the saved 96-case JSON byte for byte. The local/cloud context is explicit in the generated CLOUD_REPRODUCTION.json. It is not committed as a cloud success before execution.

## Evidence

- PROTOCOL.md: frozen design, bit accounting and limitations.
- PAPER_NOTES.md: full primary-paper reading, selected secondary-source coverage and assumptions.
- PREFLIGHT.json: all binary parents through length 8, all pairs of deleted positions, 11,256 cases.
- VALIDATION.json: independent reconstruction of 372,576 candidate memberships and all transcripts.
- results/: first preserved outcomes and descriptive summaries.
- POSTHOC_COUNTEREXAMPLE.json: a separately labeled nine-bit case needing all five fields; 34 bits versus 30. It is not included in the primary 96.
- UI_QA.md: native checks and manual coverage gaps.

The posthoc failure can be regenerated with `python posthoc_search.py`; it searches in increasing length and lexicographic source order. A raw resend would cost only 10 bits including ACK for this tiny example, so no production coding benefit is claimed there.

## Sources

The five indicator parities come from Eq. 3 and Theorem 2 of [Two Deletion Correcting Codes from Indicator Vectors](https://arxiv.org/abs/1806.09240v1), Jin Sima, Netanel Raviv and Jehoshua Bruck (2018). Pages 1–2 were read for these definitions; the remaining pages were not read for this study. Our implementation is independent exhaustive list decoding.

Text chunks come from [Project Gutenberg ebook 11](https://www.gutenberg.org/ebooks/11), Alice's Adventures in Wonderland by Lewis Carroll. The pinned input-byte selections, source URL and acquisition hash are in data/text-blocks.json. Uniform and run-pattern inputs are authored. Fixed deletion masks are validation truth; they are not provided to the decoder. No upstream PDF or source code is redistributed.
