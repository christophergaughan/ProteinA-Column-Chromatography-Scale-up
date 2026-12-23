# Protein A Capture: Column Sizing and Batch-vs-Continuous Scale-Up

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/christophergaughan/ProteinA-Column-Chromatography-Scale-up/blob/main/protein_a_ht_column_design-v2.ipynb)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)

Protein A affinity chromatography captures essentially every therapeutic monoclonal antibody on the market, and it is simultaneously the most expensive unit operation in the purification train — resin runs on the order of $10–15K per liter, which is why cycle count and resin lifetime, not binding chemistry, usually decide the economics. The step is also where a process most often fails to scale: a column that performs beautifully at 1 cm inner diameter can underperform or mechanically fail at 60 cm, at the same residence time, for reasons that have nothing to do with the isotherm.

This repository is my working through of that problem from both ends. The notebook, [`protein_a_ht_column_design-v2.ipynb`](protein_a_ht_column_design-v2.ipynb), walks from equilibrium binding to a worked 2,000 L harvest and a batch-versus-three-column continuous comparison. A separate dependency-free Python package, `protein_a_scaleup`, does the geometry and capacity bookkeeping with unit tests, so that the arithmetic is auditable independently of the narrative.

I have run Protein A and other affinity chromatography at the bench, along with size-exclusion, ion-exchange, and hydrophobic-interaction chromatography. This repository is the modeling half of that; the two inform each other, and where they disagree I have tried to say so.

> **Scope.** This is an engineering learning and sizing tool, not a validated process-design or manufacturing-control system. Datasets and simulations in the notebook are synthetic and illustrative. Every resin-specific number is a placeholder pending a cited vendor or measured value.

---

## The organizing idea: where thermodynamics stops and transport takes over

The whole notebook is one argument, and it is worth stating before the section list.

A Langmuir isotherm fitted to batch-equilibrium data gives you two **thermodynamic** quantities: the saturation capacity $q_{max}$ and the dissociation constant $K_d$. Both are properties of the resin–IgG pair at equilibrium. Neither contains any information about time. Thus the static binding capacity they imply is a *ceiling* — the capacity you would reach if you gave the column forever.

Dynamic binding capacity (DBC) is a **kinetic** quantity. It is set by how much antibody can diffuse through the film around the bead and down the pore network before the feed carries it past, which makes it a Thiele-modulus problem, not an equilibrium one. At a 6 min residence time a bead is nowhere near saturated when breakthrough begins, so DBC sits well below the static ceiling, and it falls further as residence time shortens.

The gap between those two numbers *is* the engineering problem. It is also why this package takes DBC as a user-supplied input and refuses to infer it from the fitted isotherm: there is no thermodynamic route to a kinetic quantity. Any tool that claims otherwise is extrapolating.

---

## What constant residence time does and does not preserve

Scaling at constant bed height and constant superficial velocity preserves the nominal residence time exactly. It preserves considerably less than that phrase suggests, and these are the two failure modes I would want to be asked about:

**1. Bed compression — the one that actually destroys columns.** Darcy's law says pressure drop is scale-invariant at constant superficial velocity, so the arithmetic looks safe. Reality is not, because agarose-based Protein A resins are compressible and the wall support that holds the bed up scales as perimeter over area, or $1/D$. A 60 cm column therefore has roughly one-sixtieth the wall support per unit bed volume of the 1 cm screening column it was scaled from. Past a critical velocity the pressure–flow curve goes non-linear, the bed consolidates, and the consolidation raises the pressure further — a positive feedback that ends in a collapsed bed. The mitigation is not arithmetic: it is a vendor pressure–flow curve measured at the production diameter, plus a packing study, before the velocity is fixed.

**2. Plate count does not transfer.** Height equivalent to a theoretical plate (HETP) in a 1 cm column is dominated by extra-column dispersion — tubing, fittings, the detector flow cell. In a 60 cm column the same number is dominated by distributor and collector design. Thus the two HETP values are the same quantity measured on different physics, and comparing them across scales without saying so is an apples-to-oranges comparison hiding inside a table. I report both, and I flag it.

---

## Notebook contents

Numerical results are tied to the stated assumptions, not general claims about any resin or platform.

1. **Resin selection and equilibrium binding** — Langmuir fitting via `scipy.optimize.curve_fit` on synthetic batch-equilibrium data, with a weaker-affinity comparison.
2. **Molecular scale and dynamic capacity** — IgG hydrodynamic size against pore and bead dimensions, and simulated breakthrough at several residence times. Molecular weight alone does not fix molecular dimensions; the geometric comparison carries its own assumptions.
3. **Residence time to flow rate** — tables from screening columns through production beds.
4. **Packing quality and geometry** — simulated tracer peaks, theoretical plates, HETP, reduced plate height, asymmetry, and pressure-drop scaling.
5. **Wash, elution, and cleaning** — process drivers and design considerations. Ranges given are contextual examples requiring source verification, not operating targets.
6. **Worked scale-up** — 1 cm to 60 cm inner diameter at 20 cm bed height: a 3,600-fold area increase to a 56.55 L column.
7. **Batch cycle time and productivity** — a step-by-step cycle breakdown on a 2,000 L harvest at 5 g/L over five cycles.
8. **Batch versus three-column continuous (MCC/PCC)** — resin volume, buffer consumption, and productivity.
9. **Dynamic UV breakthrough control** — a simulated differential-UV switching concept across feed titers. A concept, not an instrument-ready control algorithm.

### Reported comparisons, and how to check them

For the illustrative scenario the notebook reports a batch duration of ~8.61 h, loaded and recovered productivities of ~20.5 and ~19.5 g/L resin/h at an assumed 95% yield, and a continuous-case productivity near 47.9 g/L resin/h — roughly 62.5% less resin, 53% less buffer, and 2.3× the productivity.

Those numbers are internally consistent: 10,000 g over 8.61 h at 20.5 g/L/h back-solves to 56.6 L of resin, which is the Section 6 column. The 2–3× productivity gain is also what the periodic counter-current literature generally reports, so the result is in a believable band rather than a suspicious one.

What still needs checking before anyone leans on them: the definitions of loaded versus recovered mass, whether total resin is summed across all three columns, whether the cycle schedule is actually achievable with real wash and regeneration times, where the batch boundaries fall, and what is counted as buffer. Thus I would treat the 2.3× as a well-posed estimate rather than a measured result.

---

## Quick start

### Google Colab

Use the badge above, then **Runtime → Run all**. The notebook ships with its saved outputs; an output rendered on GitHub is not evidence that a fresh run succeeds in your environment.

### Local Python / VS Code

Python **3.10 or newer**.

```bash
git clone https://github.com/christophergaughan/ProteinA-Column-Chromatography-Scale-up.git
cd ProteinA-Column-Chromatography-Scale-up
python3 -m venv .venv
source .venv/bin/activate          # Windows: .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-notebooks.txt
python -m jupyterlab
```

In VS Code, open the repository root, install the Python and Jupyter extensions, open the notebook, and select the repository's `.venv` interpreter in the kernel picker. Inside a container, choose a kernel installed in that container and make sure this checkout is mounted there.

### Calculator only — no third-party runtime packages

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m protein_a_scaleup examples/illustrative_scaleup.json
```

The command-line interface (CLI) prints JSON to standard output and writes no files. Bad input produces an error on standard error and a nonzero exit status. An editable install exposes the shorter `protein-a-scaleup` command.

---

## The calculator

Deliberately narrower than the notebook: transparent geometry and mass/capacity bookkeeping, with no fitting, pressure prediction, breakthrough simulation, or continuous scheduling. The notebook is self-contained and does not import it.

### Inputs

| Input | Unit | Meaning |
| --- | --- | --- |
| `reference_column.diameter_cm` | cm | Reference column inner diameter |
| `reference_column.bed_height_cm` | cm | Packed-bed height, held constant during sizing |
| `load_mass_g` | g | Total target mass to load across the planned cycles |
| `dbc_mg_ml` | mg/mL resin | Your DBC, at the applicable breakthrough criterion and conditions |
| `capacity_utilization` | fraction | Allowed fraction of DBC, in (0, 1] |
| `residence_time_min` | min | Nominal bed-volume residence time at both scales |
| `cycles` | positive integer | Number of equally loaded cycles |
| `target_diameter_cm` | cm | *Optional.* A real, purchasable column diameter. See below. |

All dimensional inputs must be positive finite numbers; zero, negatives, NaN, infinity, booleans, and numeric strings are rejected, as are non-integer cycle counts. Values use the units in their names; no conversion is performed.

**Capacity utilization is not recovery yield.** A utilization of 0.8 means loading to 80% of the supplied DBC. It implies nothing about how much of the loaded material comes back off.

### Governing equations

For a cylindrical packed bed of diameter $D$, height $H$, superficial velocity $u$, volumetric flow $Q$, and nominal residence time $\tau$:

$$A = \frac{\pi D^2}{4}, \qquad V = AH, \qquad Q = \frac{uA}{60}, \qquad \tau = \frac{V}{Q} = \frac{60H}{u}$$

$$m_{\mathrm{cycle}} = \frac{V \cdot \mathrm{DBC} \cdot f}{1000}, \qquad V_{\mathrm{required}} = \frac{1000\,m_{\mathrm{total}}}{\mathrm{DBC} \cdot f \cdot n}, \qquad D_2 = \sqrt{\frac{4V_2}{\pi H}}$$

where $A$ is in cm², $V$ in mL (1 cm³ = 1 mL), $u$ in cm/h, $Q$ in mL/min, $\tau$ in min, masses in g, DBC in mg/mL, $f$ is the utilization fraction, and $n$ the cycle count. At fixed bed height and residence time, $Q_2/Q_1 = A_2/A_1 = (D_2/D_1)^2$.

This $\tau$ uses the **entire packed-bed volume**, which is the bioprocess convention, not interstitial or intraparticle volume. No porosity correction is applied, so $\tau$ is not the true contact time an antibody molecule experiences.

### Ideal sizing versus a real column

An earlier version of this tool reported "allowed load per cycle" alongside the requested load per cycle and presented the pair as a feasibility check. It is not one. Sizing the column from the load forces

$$m_{\mathrm{capacity/cycle}} = \frac{V_{\mathrm{required}} \cdot \mathrm{DBC} \cdot f}{1000} = \frac{m_{\mathrm{total}}}{n} = m_{\mathrm{load/cycle}}$$

identically, for every input. The two numbers can never disagree, so a reader comparing them and finding them equal has learned nothing.

Supplying `target_diameter_cm` fixes this. Capacity is then computed from hardware you can actually buy and is genuinely independent of the requested load, which makes `capacity_margin_g`, `dbc_fraction_used`, and `meets_load` a real check. Sizing the 100 g example below against stock column diameters:

| Diameter | Bed volume | Capacity/cycle | Margin | DBC fraction used | Feasible |
| --- | --- | --- | --- | --- | --- |
| 10 cm | 1,571 mL | 62.8 g | −37.2 g | 1.27 | **No** |
| 12.62 cm (ideal) | 2,502 mL | 100.1 g | +0.1 g | 0.80 | Yes, at zero margin |
| 14 cm | 3,079 mL | 123.2 g | +23.2 g | 0.65 | Yes |
| 20 cm | 6,283 mL | 251.3 g | +151.3 g | 0.32 | Yes |

The 10 cm column fails because it would need 127% of the supplied DBC, which no amount of utilization headroom can provide. The 14 cm column is the one you would actually buy: real hardware, 65% of DBC, and enough margin to absorb a high-titer harvest. Thus the useful output is not the ideal diameter at all — it is the margin against the nearest real column.

### Worked example

`examples/illustrative_scaleup.json` uses invented inputs, separate from the notebook scenario: 1 cm reference diameter, 20 cm bed height, 100 g total load, 50 mg/mL DBC, 0.8 utilization, 6 min residence time, one cycle. These give a 2,500 mL required bed volume, a 12.62 cm ideal diameter, 200 cm/h superficial velocity, and 416.67 mL/min flow.

> **Open item.** The 50 mg/mL DBC is invented and currently uncited. It needs replacing with a vendor-published or measured figure at a stated residence time and breakthrough criterion, with a full citation, before any number downstream of it means anything.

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
    target_diameter_cm=14.0,     # omit for ideal sizing
)
print(result.as_dict())
```

Pass arguments by keyword. The positional order of `capacity_utilization` and `residence_time_min` in the function signature does not match the order of the input table above, and a positional caller gets silently wrong physics.

---

## Repository structure

```text
.
├── protein_a_ht_column_design-v2.ipynb  # Primary notebook
├── protein_a_scaleup/
│   ├── __init__.py                      # Public calculation API
│   ├── __main__.py                      # JSON-driven CLI
│   └── calculator.py                    # Unit-explicit calculations
├── examples/illustrative_scaleup.json   # Invented calculator inputs
├── tests/                               # Standard-library unit tests
├── .github/workflows/tests.yml          # Automated checks
├── pyproject.toml, requirements*.txt, LICENSE, README.md
```

`data/private/`, `.env`, virtual environments, and `results/` are git-ignored. Ignore rules are a convenience, not a substitute for reviewing staged files, and they do not remove already-tracked content.

## Testing

```bash
python -m unittest discover -s tests -v
python -m compileall -q protein_a_scaleup tests
python -m protein_a_scaleup examples/illustrative_scaleup.json
```

Tests cover geometry, mL/L and mg/g conversions, minute/hour conversions, scale-factor consistency, cycle accounting, invalid inputs, CLI behavior, and notebook structure. GitHub Actions runs them on Python 3.10, 3.12, and 3.14. The automated checks **do not execute the notebook** and do not establish scientific validity.

## Known limitations

1. **DBC is yours to supply.** It depends on resin, residence time, breakthrough definition, feed composition, and operating conditions. The tool will not infer it.
2. **Constant bed height and velocity preserve nominal residence time only** — not pressure drop, flow distribution, mass transfer, or product quality. See bed compression above.
3. **Pressure-drop illustrations are not hydraulic data.** They do not substitute for vendor pressure–flow curves, column and pump limits, or compressible-bed characterization at the production diameter.
4. **Multi-cycle accounting assumes repeatable capacity.** Resin aging, cleaning-in-place effects, hold times, equilibration, and turnaround scheduling are not modeled.
5. **No quality prediction.** Recovery, purity, aggregate removal, impurity clearance, leachables, and viral clearance are all out of scope.
6. **`capacity_utilization` silently defaults to 0.8** in `binding_capacity_g` and `required_resin_volume_ml`. A caller who forgets it gets a plausible wrong number rather than an error. Making it required is a one-line change I have not yet made, because it breaks the current test calls.

## Next steps

1. Replace the invented DBC with a cited vendor or measured value at a stated breakthrough criterion.
2. Add the available-column-size table so the tool recommends real hardware directly instead of an ideal diameter.
3. Add a pressure-drop constraint check against a supplied vendor curve, with bed-compression limits at the target diameter.
4. Embed the breakthrough-versus-residence-time and batch-versus-continuous figures in this README.

## License

[MIT License](LICENSE), copyright Christopher Gaughan.
