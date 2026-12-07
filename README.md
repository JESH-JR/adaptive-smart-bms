# Drift-Gated Adaptive BMS for EV Battery Packs

A battery management system (BMS) that **notices when an EV battery has aged and re-tunes itself**, without being fooled into reporting ageing on a healthy pack.

![MATLAB](https://img.shields.io/badge/MATLAB-R2025a-orange) ![Simulink](https://img.shields.io/badge/Simulink-Simscape%20Battery-blue) ![Python](https://img.shields.io/badge/Python-3.12-green) ![Status](https://img.shields.io/badge/paper-under%20review-lightgrey)

> Simulation study. Course project for **23EEE332 Energy Storage Systems**, Amrita School of Engineering, Coimbatore, extended into a journal paper (under review, *Journal of Energy Storage*).

---

## Contents

1. [The idea in one minute](#the-idea-in-one-minute)
2. [Results](#results)
3. [Quick start (no MATLAB needed)](#quick-start-no-matlab-needed)
4. [What is in each folder](#what-is-in-each-folder)
5. [Scripts and what they produce](#scripts-and-what-they-produce)
6. [Running the Simulink models](#running-the-simulink-models)
7. [Limitations](#limitations)
8. [Team and data sources](#team-and-data-sources)

---

## The idea in one minute

A BMS estimates **state of charge (SOC)** and **state of health (SOH)** from voltage, current and temperature, using a model of the cell. As the cell ages, its internal resistance rises and its capacity falls, so a BMS that keeps the fresh-cell model slowly gets SOC wrong.

Updating the model all the time fixes SOC, but it also lets sensor noise pull the model around. On a **healthy** pack that showed up as a false health loss: SOH dropped to 71 % on a pack that had not aged.

This project adds a **gate**: the model is only re-tuned once a statistical test says the cell has really changed.

| Step | What it does |
|---|---|
| 1. SOC estimate | Coulomb counting, corrected by the voltage error through the OCV curve |
| 2. Drift test | Mahalanobis distance of the voltage error; drift is flagged only when **2 of the last 3** samples exceed the threshold (τ = 3.5) |
| 3. Recalibration | After drift is flagged: resistance R0 by forgetting-factor RLS (λ = 0.95), capacity from rest points spanning ≥ 10 % SOC |
| 4. Health | SOH = 0.7 × capacity ratio + 0.3 × resistance ratio, never allowed to rise |

The plant is a Simulink model of a **98S30P Molicel P45B pack (47.6 kWh)** in a small car, driven through **Eco, Normal and Sport** cycles. The same BMS is then run, unchanged, on a **Panasonic NCR18650BD** pack and an **A123 LFP** pack.

---

## Results

All numbers are from simulation, averaged over **30 sensor-noise seeds**. Ageing is imposed at t = 300 s: resistance × 2, capacity −20 %.

| | P45B | NCR | LFP |
|---|---|---|---|
| Sport SOC error after ageing, static BMS → gated BMS | 2.00 → **0.55 %** | 3.28 → **1.39 %** | 39.6 → 10.6 % |
| SOC error reduction on the independent plant (Eco / Normal / Sport) | 22 / 40 / **69 %** | 65 / 74 / **88 %** | 9 / 48 / 28 % |
| Aged capacity estimated in a deep Sport discharge | within **0.2 %** | within **0.2 %** | 11.5 % high |
| False alarms on healthy packs / ageing detected | **2.2 % / 96.7 %** | **2.2 % / 100 %** | 81 % / 67 % |

**In short:** the gated BMS works on both nickel-based packs. It fails on LFP, because LFP's flat voltage curve tells the BMS almost nothing about SOC.

<p align="center">
  <img src="04_results/packs/cross_pack_summary.png" width="900" alt="SOC error of the static and gated BMS for the three packs, and detector false-alarm and detection rates"><br>
  <em>SOC error of the static (hatched) and gated (solid) BMS for the three packs, and the drift detector's false-alarm and detection rates.</em>
</p>

<p align="center">
  <img src="04_results/paper_figures/sport_aged_comparison.png" width="420" alt="Sport cycle with ageing at 300 s: SOC, drift statistic and tracked resistance"><br>
  <em>P45B, Sport cycle, ageing at 300 s. Top: the static BMS (red) drifts off while the adaptive one (blue) follows the true SOC. Middle: the drift statistic crosses the threshold right after ageing. Bottom: the resistance estimate climbs to the new 20 mΩ.</em>
</p>

The learned estimators reach **1.7 % SOC RMSE** (random forest, LG HG2 data, random split; about 3–6 % on recordings held out whole) and **2.35 % SOH RMSE** on NASA cells left out of training. A gap-aware KNN fills sensor dropouts with **21 % less current error** than linear interpolation.

---

## Quick start (no MATLAB needed)

The Simulink exports are already in `03_data`, so the Python side runs on its own.

```bash
git clone https://github.com/JESH-JR/adaptive-smart-bms.git
cd adaptive-smart-bms/02_scripts/python
pip install -r requirements.txt

python bms_pipeline_v2.py        # run the BMS on all three drive cycles (a few seconds)
streamlit run dashboard_v2.py    # open the dashboard in your browser
```

`bms_pipeline_v2.py` prints a table and writes plots to `04_results/adaptive_bms/`. With the default settings it reproduces the stored results exactly; for example, Sport adaptive SOC RMSE is 0.483 %.

In the dashboard, pick a pack in the sidebar. To watch the BMS run live, open the **Live UDP** tab, press **Start listening**, then **Send demo stream**.

---

## What is in each folder

| Folder | Contents |
|---|---|
| `01_model/` | Simulink models of the three packs and their Battery Builder libraries |
| `02_scripts/matlab/` | Drive profiles, simulation runs, CSV export, pack builders, UDP sender |
| `02_scripts/python/` | The BMS, robustness studies, figures, imputation, SOC/SOH models, dashboards |
| `03_data/` | Simulink exports (`simulink_exports/`, `packs/`), UDP streams, drive profiles |
| `04_results/` | Everything the scripts write: P45B results at the top level, NCR and LFP under `packs/` |
| `05_report/` | End-semester presentation |
| `06_admin/` | Handover notes |
| `CHANGELOG.md` | History, and which paper sections are not in this repository yet |

The public datasets (LG HG2, NASA) are not included because they are over 1 GB. They are only needed for `shap_lime.py` and `soh_nasa.py`; see [Team and data sources](#team-and-data-sources).

---

## Scripts and what they produce

Run from `02_scripts/python`.

| Script | What it does | Output folder |
|---|---|---|
| `bms_pipeline_v2.py` | Fresh, aged-static and aged-adaptive BMS on all three cycles (seed 42) | `04_results/adaptive_bms/` |
| `bms_robustness.py` | 30 seeds, independent table plant, threshold sweep, sensor offset (slow) | `04_results/robustness/` |
| `bms_revision2.py` | 2-of-3 detector rule, capacity guard, paired statistical tests | `04_results/revision2/` |
| `make_paper_figures.py`, `make_extra_figures.py` | Paper-style figures | `04_results/paper_figures/` |
| `knn_imputation.py --can` | Sensor-dropout benchmark (linear vs KNN vs hybrid) | `04_results/imputation_can/` |
| `shap_lime.py` | Random-forest SOC on LG HG2, explained with SHAP and LIME | `04_results/xai_soc_lghg2/` |
| `soh_nasa.py` | SOH models on NASA cells, leave-one-cell-out | `04_results/soh_nasa/` |
| `dashboard_v2.py` | Streamlit dashboard, three packs, live UDP | – |
| `tools/run_pack_analysis.sh NCR` | All of the above for one extra pack (about 20 min) | `04_results/packs/NCR/` |

**Choosing a pack:** set `ESS_PACK` to `P45B` (default), `NCR` or `LFP`. For LFP, also set `ESS_OCV=pchip`, as in the paper.

```bash
ESS_PACK=NCR python bms_pipeline_v2.py                 # macOS / Linux / Git Bash
$env:ESS_PACK="NCR"; python bms_pipeline_v2.py         # Windows PowerShell
```

All folder paths are defined in one file, `02_scripts/python/ess_paths.py`.

---

## Running the Simulink models

Needs MATLAB **R2025a** with Simulink, Simscape and Simscape Battery.

```matlab
cd adaptive-smart-bms
setup_paths            % adds the folders to the path and opens 01_model
export_timeseries      % P45B, three cycles  -> 03_data/simulink_exports
run_pack('NCR')        % NCR pack            -> 03_data/packs/NCR
run_pack('LFP')        % LFP pack            -> 03_data/packs/LFP
```

To stream to the dashboard from MATLAB instead of the demo button, run `udp_stream_pack` (set the pack and mode at the top of the file).

---

## Limitations

- **Simulation only.** The ageing is imposed numerically and no measured battery data were used to evaluate the BMS.
- **Narrow SOC window.** The custom cycles drain little charge, so capacity can only be identified in deep discharge.
- **Not chemistry-independent.** LFP needs a finer OCV table than the 5 % one used here.
- **Average-cell model.** Ageing confined to a few cells in the pack is not detected.

---

## Team and data sources

**Authors:** Bakkiyaraj P, Jeshnu Pranav G, Saarvesh R, Priyadharshan G. **Guide:** Dr. D. Kavitha, Department of EEE, Amrita School of Engineering, Coimbatore.

**Data:**
- LG 18650HG2 Li-ion battery data, P. Kollmeyer et al., McMaster University, Mendeley Data, doi:10.17632/cp3473x7xv.3. Extract into `03_data/datasets/lg_hg2_data/`.
- NASA Ames Prognostics Center of Excellence battery data set (B. Saha and K. Goebel). Place `B0005.mat`, `B0006.mat`, `B0007.mat` and `B0018.mat` in `03_data/datasets/datasets/nasa/`.
- Panasonic NCR18650BD and A123 ANR26650 cell data from the Simscape Battery part collection (MATLAB R2025a).
