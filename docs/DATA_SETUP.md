# Getting the data and running the analyses

Written 6 December 2026. The datasets are not in this repository; their terms are in `README.md` (section Data) and
`LICENSES.md`.

## 1. Download

| File | Where to get it | Size (bytes) | SHA-256 as used in the study | Needed by |
| --- | --- | --- | --- | --- |
| `UNSW_NB15_training-set.csv` | UNSW-NB15 project page, https://research.unsw.edu.au/projects/unsw-nb15-dataset (the "training and testing set" CSV files) | 32,293,018 | `bec7dd5ec88dc2a0ccc7a07879d338395ed7421750f675fd0339e07dfe0648fa` | most scripts |
| `UNSW_NB15_testing-set.csv` | as above | 15,380,800 | `734fe6642edf758f7c94d7d9149426b49d202fe8e7bf0bef47392489c3c0a559` | most scripts, `unsw_labels.py` |
| `KDDTrain+.txt` | NSL-KDD, https://www.unb.ca/cic/datasets/nsl.html | 19,109,424 | `1b86d2f957b33082081bba410fe129b475efebcc13c9014c3f447c8271aadf95` | r05, r12 |
| `KDDTest+.txt` | as above | 3,441,513 | `fa46b0935342616aa83b7c2578db355b6a7aaabbc492248172c7a1e8b7ab8f84` | r05, r12 |
| `cicids2017_cleaned.csv` | Kaggle `ericanacletoribeiro/cicids2017-cleaned-and-preprocessed` (third-party cleaned version of CICIDS2017) | 717,247,573 | `0ce5a39edffcde3fce59d0dc4aabc9b1f6acab2c626fd7163be9c694f224c292` | r07, r08, r12, r22 |
| `balanced_7classes_500000_each.csv` | Kaggle `kibremogesf/kibremoges` (third-party subsample of CICIoT2023) | 943,971,925 | `e09635e13f7562d0d2ecdbb06717fc2066ce1ffd36f34c7c52638eeb78e7be20` | r07, r12, r22 |

The hashes of the four public files come from `results/revision/r23_provenance_manifest.json`. A copy whose only
difference is its line endings (LF instead of CRLF, as some downloads and unpacking tools produce) has a different hash
but the same content; `src/04_revision/hash_line_endings.py` shows both hashes, and the runners report such a copy as
"same content, other line endings". The full hashes of the two CIC files were recorded by
`src/04_revision/record_cic_hashes.py` on the first author's computer on 6 December 2026
(`results/revision/r23_cic_hashes.json`); `reproduce.py` checks the files against them.

## 2. Place the files

Put all six files in `data/` (or in the repository root). Do not rename them. `.gitignore` keeps them out of Git.

## 3. Environment

Python 3.13 or 3.14 with the exact library versions:

    python -m venv .venv
    .venv/bin/python -m pip install -r requirements-lock-full.txt      # Windows: .\.venv\Scripts\python.exe

`requirements-lock.txt` lists the five direct libraries only; `requirements-lock-full.txt` lists the whole environment of
the cloud runs.

## 4. Run

| Command | What it does | Time on a laptop |
| --- | --- | --- |
| `python src/04_revision/reproduce.py` | reruns r01 to r22, r25 and r26 whose data are present, compares every output with the stored one, keeps the new outputs in its report folder and puts the stored files back | about one hour with all six files |
| `python src/04_revision/run_review_analyses.py` | reruns r28 to r36 twice and compares each output with the stored one | about 15 minutes |
| `python src/04_revision/unsw_labels.py restore` / `strip` / `check` | puts the UNSW-NB15 labels back into the stored files from your copy of the dataset, removes them again, or checks that none is left (`reproduce.py` does restore and strip itself) | seconds |

Reports are written under `results/reproduction/<date>_<time>*/`. Scripts whose data are missing are skipped and listed
as such; in the public-safe release v2.2.0 this includes every script that reads the coded expert data, which that
release does not hold (`data/README.md`).
