# Sacher–Demel: Safe Collective Identification in Membrane Trees

Reproducibility code for the manuscript **“You Cannot Have Your Sachertorte and Eat It Too: Safe Collective Identification in Membrane Trees”** (prepared for *Acta Informatica*).

The Python program checks the two-subtree identification-capacity criterion against an independent exhaustive search for adaptive decision strategies. It also constructs fixed binary signatures and simulates the six-location P-system example, including the subsequent execution of six reserved services.

The program **does not prove the general mathematical theorem**. The manuscript contains the proofs; the code independently checks finite instances and the worked P-system implementation.

## Requirements

- Python **3.10 or later**.
- **No third-party packages** (Python standard library only).

## Run

From the repository's root directory:

```bash
python sacher_demel.py
```

The program prints its verification results and raises an `AssertionError` if any check fails. For a reproducible saved log:

```bash
python sacher_demel.py > results/verification_results.txt
```

The expected output is included in `results/verification_results.txt`.

## What is checked?

- Exhaustive comparison of the decision-tree search with the exact two-branch feasibility criterion on **1,485** small instances.
- Maximum-capacity values for small budgets, with an explicit cap of seven hypotheses in this particular test.
- The six-location instance with budgets `B = 3`, `b_A = b_C = 2`; the constructed signatures are `001, 011, 000, 100, 110, 010`.
- The P-system simulation for each of the six possible locations of the hidden marker, yielding **11 parallel diagnosis steps**, followed by **7 service steps**, with **151 generated rules**.

The simulator verifies that the concurrently enabled rule instances are jointly feasible in the reached configurations. For the generated example, this makes their simultaneous application the unique maximal rule multiset. The simulation does not exhaust all possible P systems or establish general correctness beyond the model and instances it implements.

## Source repository

https://github.com/RGNC/sacher-demel-safe-identification

## Repository files

```text
sacher-demel-safe-identification/
├── sacher_demel.py
├── README.md
├── CITATION.cff
├── LICENSE
├── .gitignore
└── results/
    └── verification_results.txt
```

## Citation

Citation metadata for this code, including the authors and repository address, is provided in [`CITATION.cff`](CITATION.cff). The code accompanies the manuscript *You Cannot Have Your Sachertorte and Eat It Too: Safe Collective Identification in Membrane Trees*.

## License and availability

This repository is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for the full license text. When reusing or redistributing the code, retain the copyright and license notices.

