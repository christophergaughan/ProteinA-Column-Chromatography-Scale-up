# High-Throughput Protein A Column Design & Scale-Up

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/christophergaughan/ProteinA-Column-Chromatography-Scale-up/blob/main/protein_a_ht_column_design-v2.ipynb)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)

A bioprocess-engineering learning and calculation project for **Protein A affinity chromatography** and monoclonal-antibody capture, connecting high-throughput screening concepts with manufacturing-scale column sizing.

The main resource is [`protein_a_ht_column_design-v2.ipynb`](protein_a_ht_column_design-v2.ipynb), covering batch capture and illustrative three-column continuous chromatography (MCC/PCC). A separate, dependency-free Python package provides reusable geometry, capacity, flow, and residence-time calculations with unit tests.

> **Scope:** This is an educational and preliminary engineering tool, not a validated process-design or manufacturing-control system. Notebook datasets and simulations are illustrative. They are not proprietary operating data, validated resin specifications, or guarantees of productivity, yield, pressure, or product quality.

## Notebook topics

The supplied notebook includes the following sections. Numerical comparisons are tied to its chosen assumptions, not general claims about a resin or chromatography platform.

1. **Resin selection and equilibrium binding:** Langmuir-isotherm fitting with `scipy.optimize.curve_fit` on synthetic batch-equilibrium data, including comparison with weaker-affinity examples.
2. **Molecular scale and dynamic binding capacity:** IgG size, pore and bead dimensions, and simulated breakthrough behavior at different residence times. Molecular weight alone does not determine molecular dimensions; geometric comparisons depend on additional assumptions.
3. **Residence time to flow rate:** tables spanning small screening columns through larger packed beds.
4. **Packing quality and geometry:** simulated tracer peaks, theoretical plates, HETP, reduced plate height, asymmetry, and illustrative pressure-drop scaling.
5. **Wash, elution, and cleaning:** discussion of process drivers and design considerations. Treat stated ranges as contextual examples requiring source and application verification, not universal operating targets.
6. **Worked scale-up:** a nominal 1 cm to 60 cm inner-diameter comparison at 20 cm bed height, corresponding geometrically to a 3,600-fold area increase and a roughly 56.55 L large column.
7. **Batch cycle time and productivity:** a multi-step cycle-time breakdown using an illustrative 2,000 L harvest at 5 g/L and five cycles.
8. **Batch versus three-column continuous operation:** scenario-dependent resin-volume, buffer-consumption, and productivity comparisons.
9. **Dynamic UV breakthrough control:** a simulated differential-UV switching concept under different feed titers; not an instrument-ready or validated control algorithm.

### Interpreting the notebook's reported comparisons

The supplied documentation reports, for its illustrative scenarios, a batch duration of approximately 8.61 h, loaded/recovered productivities of approximately 20.5/19.5 g/L resin/h at an assumed 95% yield, and a continuous-case productivity near 47.9 g/L resin/h. It also reports approximately 62.5% less resin, 53% less buffer, and 2.3× higher productivity in the continuous comparison.

**These are reported example outputs, not independently reproduced results from this initialization.** Before using or comparing them, run the notebook and check the definitions of loaded versus recovered mass, total resin across all columns, cycle scheduling, batch boundaries, buffer accounting, and recovery assumptions.

## Quick start

### Option 1: Google Colab

Open the **Open In Colab** badge above, review the notebook, and select **Runtime → Run all**. The link becomes usable after the notebook is committed and pushed to `main`.

The notebook uses NumPy, pandas, Matplotlib, SciPy, and IPython. Colab commonly includes these libraries, but versions and availability can change. Local setup below provides an explicit dependency list.

### Option 2: Local Python / VS Code

Python **3.10 or newer** is the supported version for the repository. From a terminal:

```bash
git clone https://github.com/christophergaughan/ProteinA-Column-Chromatography-Scale-up.git
cd ProteinA-Column-Chromatography-Scale-up
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-notebooks.txt
python -m jupyterlab
```

On Windows PowerShell, activate with `.\.venv\Scripts\Activate.ps1` instead.

In VS Code:

1. Open this repository's root folder.
2. Install the Python and Jupyter extensions if needed.
3. Open `protein_a_ht_column_design-v2.ipynb`.
4. Select the repository's `.venv` Python interpreter in the notebook kernel picker.
5. Review inputs, then run cells in order or use **Run All**.

If working inside a container, choose a kernel installed **inside that container** and ensure this checkout is mounted there. The separate lessons container is not automatically attached to this repository.

The supplied notebook is preserved with its existing saved outputs. An output displayed on GitHub is not evidence that a fresh execution has succeeded in your current environment.

### Option 3: Calculator only — no third-party runtime packages

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m protein_a_scaleup examples/illustrative_scaleup.json
```

The CLI prints JSON to standard output and writes no files. Missing, malformed, or invalid inputs produce an error on standard error and a nonzero exit status.

An optional editable installation exposes the shorter command:

```bash
python -m pip install -e .
protein-a-scaleup examples/illustrative_scaleup.json
```

`requirements.txt` documents the absence of third-party runtime dependencies. `requirements-notebooks.txt` installs the optional notebook dependency group defined in `pyproject.toml`. Version ranges are compatibility constraints, not a fully pinned or validated environment.

## Supplementary calculator

The package is intentionally narrower than the notebook: it performs transparent geometry and mass/capacity bookkeeping, not fitting, pressure prediction, breakthrough simulation, or continuous-column scheduling. The existing notebook remains self-contained and does not import this package.

### Inputs and units

| Input | Unit | Meaning |
| --- | --- | --- |
| `reference_column.diameter_cm` | cm | Reference column inner diameter |
| `reference_column.bed_height_cm` | cm | Packed-bed height, preserved during sizing |
| `load_mass_g` | g | Total target-molecule mass to load over the planned cycles |
| `dbc_mg_ml` | mg/mL resin | User-supplied DBC at the applicable breakthrough criterion and conditions |
| `capacity_utilization` | fraction | Allowed fraction of DBC, greater than 0 and no more than 1 |
| `residence_time_min` | min | Nominal packed-bed-volume residence time at both scales |
| `cycles` | positive integer | Number of equally loaded cycles, assuming unchanged usable capacity |

All dimensional inputs must be positive finite numbers; zero, negative values, NaN, infinity, booleans, and numeric strings are rejected. Fractional cycle counts are rejected. Values use the units in their names; automatic conversion from other units is not performed.

**Capacity utilization is not recovery yield.** A utilization of 0.8 means loading to 80% of the supplied DBC. It does not imply that 80% of loaded material is recovered.

### Governing equations

For a cylindrical packed bed with diameter $D$, height $H$, superficial linear velocity $u$, volumetric flow $Q$, and nominal residence time $\tau$:

- Cross-sectional area: $A = \pi D^2 / 4$, in cm².
- Bed volume: $V = AH$, in mL because 1 cm³ = 1 mL.
- Flow from velocity: $Q = uA / 60$, in mL/min when $u$ is in cm/h.
- Nominal residence time: $\tau = V/Q = 60H/u$, in minutes.
- Effective per-cycle load: $m_{\mathrm{cycle}} = V \times \mathrm{DBC} \times f / 1000$, in g.
- Required resin volume: $V_{\mathrm{required}} = 1000m_{\mathrm{total}} / (\mathrm{DBC} \times f \times n)$, in mL for $n$ cycles and utilization fraction $f$.
- At fixed bed height and residence time: $D_2 = \sqrt{4V_2/(\pi H)}$, and $Q_2/Q_1 = A_2/A_1 = (D_2/D_1)^2$.

This $\tau$ uses the **entire packed-bed volume**, not interstitial liquid volume or intraparticle pore volume. No bed-porosity correction is applied.

### Illustrative CLI example

`examples/illustrative_scaleup.json` supplies **invented demonstration inputs**, separate from the larger notebook scenario:

- 1 cm reference diameter and 20 cm bed height.
- 100 g total load, 50 mg/mL DBC, and 0.8 utilization.
- 6 min nominal residence time and one planned cycle.

The equations give:

| Quantity | Approximate result |
| --- | --- |
| Required bed volume | 2,500 mL / 2.5 L |
| Target diameter at 20 cm height | 12.62 cm |
| Superficial velocity | 200 cm/h |
| Target flow | 416.67 mL/min |
| Allowed load per cycle | 100 g |

The diameter is an ideal mathematical result, **not** a commercially selected column size. Real selection requires rounding to available hardware, recalculating capacity and flow, and checking operating constraints.

### Python API

```python
from protein_a_scaleup import Column, feed_mass_g, scale_up

result = scale_up(
    reference=Column(diameter_cm=1.0, bed_height_cm=20.0),
    load_mass_g=feed_mass_g(feed_volume_l=20.0, titer_g_l=5.0),
    dbc_mg_ml=50.0,
    capacity_utilization=0.8,
    residence_time_min=6.0,
    cycles=1,
)
print(result.as_dict())
```

## Repository structure

```text
.
├── protein_a_ht_column_design-v2.ipynb  # Supplied primary notebook
├── protein_a_scaleup/
│   ├── __init__.py                     # Public calculation API
│   ├── __main__.py                     # JSON-driven CLI
│   └── calculator.py                   # Unit-explicit calculations
├── examples/
│   └── illustrative_scaleup.json       # Invented calculator inputs
├── tests/                             # Standard-library unit tests
├── .github/workflows/tests.yml         # Automated checks
├── .gitignore
├── pyproject.toml
├── requirements.txt
├── requirements-notebooks.txt
├── README.md
└── LICENSE
```

`data/private/`, `.env` files, virtual environments, and `results/` are ignored locally. Ignore rules are a convenience, not a substitute for reviewing staged files; they do not remove already tracked content.

## Testing

With a repository-local virtual environment active, run from the repository root:

```bash
python -m unittest discover -s tests -v
python -m compileall -q protein_a_scaleup tests
python -m protein_a_scaleup examples/illustrative_scaleup.json
```

Tests cover geometry, mL/L and mg/g conversions, minute/hour conversions, scale-factor consistency, cycle accounting, invalid inputs, CLI behavior, and basic notebook structure. GitHub Actions runs the standard-library tests on Python 3.10, 3.12, and 3.14.

Automated checks **do not execute the notebook** or establish scientific validity. Notebook imports, fitting convergence, plots, and simulated control behavior must be checked by running it in the selected environment.

## Assumptions, limitations, and responsible use

- DBC depends on resin, residence time, breakthrough definition, feed composition, and operating conditions. Supply a measured or justified value relevant to the case; the calculator does not infer it from a static Langmuir isotherm.
- Constant bed height and superficial velocity preserve nominal residence time, not necessarily pressure drop, distribution quality, mass-transfer behavior, or process performance.
- Pressure-drop illustrations do not replace resin/vendor hydraulic data, column limits, pump limits, packing studies, or compressible-bed characterization.
- Multiple cycles assume repeatable effective capacity and equal load distribution. Resin aging, cleaning effects, hold times, equilibration, and turnaround scheduling are not modeled by the CLI.
- The CLI does not predict recovery, purity, aggregate removal, impurity clearance, leachables, or viral clearance.
- MCC/PCC comparisons require consistent system boundaries, total resin accounting, achievable scheduling, buffer definitions, and recovery assumptions.
- Literature and vendor ranges in the supplied notebook need application-specific source verification before engineering use.
- This public repository should contain only material authorized for public sharing. Do not add proprietary batch records, credentials, patient information, or confidential process data.

## Next steps

1. Run the supplied notebook in a selected kernel and review its saved versus freshly generated outputs.
2. Document sources and experimental conditions for resin-specific DBC, pressure-flow, and packing-quality inputs.
3. Add measured-data fixtures only when sharing is authorized, along with uncertainty and acceptance criteria.
4. Extend calculations for available column sizes, cycle scheduling, and pressure constraints with tests and explicit assumptions.

## License

[MIT License](LICENSE), copyright Christopher Gaughan. See the license for permissions and warranty limitations.
