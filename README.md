# FF1 Pseudonymization of Indonesian NIK

Code and results for the paper *Tweakable FF1 Format-Preserving Encryption for Unlinkable
Pseudonymization of Indonesian NIK across Shared Datasets*.

Each 16-digit NIK is encrypted with FF1 (AES-256). The dataset identifier is the tweak, so the same
NIK gets a different pseudonym in every dataset.

## Contents

| Path | Description |
|---|---|
| `src/ff1.py` | FF1 encryption and decryption (NIST SP 800-38G) |
| `src/pseudonym.py` | Pseudonymization scheme: mode A, mode B, re-linking |
| `src/baselines.py` | SHA-256, HMAC-SHA256, AES-256-GCM |
| `src/gen_data.py` | Synthetic NIK and dataset generator |
| `tests/test_ff1.py` | NIST sample vectors and round-trip tests |
| `experiments/` | Experiment, plot, and diagram scripts |
| `results/` | CSV files and figures used in the paper |

## Setup

Tested with Python 3.12 on Windows 11.

```
pip install -r requirements.txt
```

## Usage

```
python tests/test_ff1.py                  
python experiments/e1_correctness.py      # correctness
python experiments/e236_linkability.py    # join, linkability, re-linking
python experiments/e4_bruteforce.py       # brute force, uses 8 processes
python experiments/e5_performance.py      # throughput
python experiments/plots.py               # result charts
python experiments/diagrams.py            # FF1 and scheme diagrams
```

Each script overwrites its files in `results/`. Timing results depend on the machine; the published
ones come from the machine in `results/environment.json`.

## Results

| File | In the paper |
|---|---|
| `e1_correctness.csv` | Table III |
| `e2_internal_join.csv` | Section IV-C |
| `e3_linkability.csv` | Fig. 3 |
| `e3b_quasi_identifiers.csv` | Table IV |
| `e4_bruteforce.csv` | Table V |
| `e5_performance.csv` | Fig. 4, Table VI |
| `e6_relinking.csv` | Section IV-H |

## Notes

- All NIK are synthetic and use the fictitious province code 99.
- The keys in `experiments/common.py` are fixed so that results can be repeated.
- This is a study implementation. It is not hardened against side-channel attacks.
