# DPS QKD simulation (Python)

 *Python simulation of Differential Phase Shift (DPS) quantum key distribution — channel loss, interferometry, QBER, and post-processing.*

## Overview

This repository implements a **DPS QKD**-style protocol simulation in Python:

- `**internship_cow.py*`* — Main line: weak coherent pulses, optical channel loss, Mach–Zehnder-style interference, detector statistics, QBER estimation, and key post-processing style steps. (The filename **“internship_cow”** is a project codename, not related to agriculture.)
- `**dps_intern.py`** — Supporting Mach–Zehnder / phase trial and visibility-style experiments.

The code is for **learning and experimentation**, not a certified cryptographic product.

## Dependencies

- Python 3
- `numpy`

Use a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate   # Linux/macOS
# .venv\Scripts\activate    # Windows
pip install numpy
python internship_cow.py
```



