# Adaptive Smart BMS — Project Handover

**Course:** 23EEE332 Energy Storage Systems, end-semester project
**Deadline:** 14 October 2026
**Repo:** https://github.com/JESH-JR/adaptive-smart-bms (private)
**Status:** all technical work done and tested. Remaining: GitHub clean-up, then the paper.

Read this before changing anything. Section 7 lists the traps we already fell into.

---

## 1. What the project is

A software-only Battery Management System for a simulated 400 V EV pack.

- **Simulink** plays the car: a 98S30P pack of Molicel INR-21700-P45B cells (about 408 V full) driven through Eco, Normal and Sport cycles for 1800 s.
- **Python** plays the BMS: it estimates SOC and SOH, detects when the battery has aged, recalibrates its own parameters, and explains its predictions.
- A **Streamlit dashboard** shows everything, including a live MATLAB → Python UDP stream.

```
Simulink 98S30P pack (Eco / Normal / Sport, 1800 s, 10 s samples)
        │  CSV export  or  live UDP (127.0.0.1:5005)
        ▼
Python adaptive BMS (bms_pipeline_v2.py)
   1. Pack → cell scaling (V / 98, I / 30)
   2. OCV-SOC curve identified from the fresh simulation
   3. SOC = Coulomb counting + Luenberger OCV correction
   4. Mahalanobis drift detection (baseline = first 180 s, threshold 3.5)
   5. FFRLS recalibration of R0, capacity from rest points
   6. Monotonic SOH = 0.7 × capacity ratio + 0.3 × resistance ratio
        │
        ├── Ageing test: R0 ×2, capacity −20 % injected at t = 300 s
        ├── KNN imputation of sensor dropouts   (knn_imputation.py)
        ├── ML SOC + SHAP/LIME on LG HG2         (shap_lime.py)
        ├── ML SOH + SHAP on NASA cells          (soh_nasa.py)
        ▼
Streamlit dashboard (dashboard.py, 7 tabs)
```

---

## 2. Progress

| Item | Status | Notes |
|---|---|---|
| Simulink pack, 3 drive modes | ✅ | `ESSSimulation.slx`, CSVs exported |
| Adaptive BMS pipeline | ✅ | `bms_pipeline_v2.py` (v1 was broken, see §7) |
| Aged pack + drift detection + recalibration | ✅ | Fresh / Aged-static / Aged-adaptive comparison |
| ML SOC + SHAP + LIME (LG HG2) | ✅ | |
| ML SOH + SHAP (NASA) | ✅ | Leave-one-battery-out validation |
| KNN imputation (PPT objective 1) | ✅ | Gap-aware hybrid |
| MATLAB → Python UDP bridge (PPT objective 3) | ✅ | Uses Java sockets, no toolbox needed |
| Dashboard (PPT objective 4) | ✅ | Streamlit, not Flask |
| GitHub repo + README | ✅ | |
| GitHub clean-up | ⏳ | Steps in §8 |
| **Paper** | ⏳ | Not started. See §9 |
| COMSOL thermal | ❌ | Optional, skipped |

---

## 3. Setup

**Software:** Python 3.12, MATLAB R2025a (Simulink + Simscape). The Instrument Control Toolbox is **not** installed, so `udpport` does not work; `udp_stream.m` uses Java sockets instead.

```
pip install numpy pandas scipy scikit-learn matplotlib shap lime streamlit plotly
```

**Everything assumes the project lives at `C:\ESS`.** Scripts use that path directly. Don't move files into subfolders yet (see §8).

**Datasets (not in the repo, over 1 GB):** extract `datasets.zip` into `C:\ESS\datasets`, then:

| Dataset | Path the scripts expect |
|---|---|
| NASA PCoE (B0005, B0006, B0007, B0018) | `C:\ESS\datasets\datasets\nasa\B00xx.mat` |
| LG 18650HG2 (McMaster) | `C:\ESS\datasets\lg_hg2_data\Train\TRAIN_LGHG2@n10degC_to_25degC_Norm_5Inputs.mat` |

The LG HG2 data is a zip inside the zip. To extract it:
```
Expand-Archive -Path "C:\ESS\datasets\datasets\lg_hg2\LG 18650HG2 Li-ion Battery Data and Example Deep Neural Network xEV SOC Estimator Script\LG_HG2_Prepared_Dataset_McMasterUniversity_Jan_2020\LGHG2@n10C_to_25degC.zip" -DestinationPath "C:\ESS\datasets\lg_hg2_data" -Force
```

---

## 4. File map

**Simulink / MATLAB**

| File | Purpose |
|---|---|
| `ESSSimulation.slx` | Main model: pack + load |
| `P45B_98S30P_Library_lib.slx`, `+P45B_98S30P_Library/` | Cell/module library |
| `setup_battery_component.m` | Rebuilds the 7S30P module component (its OCV table is a placeholder, see §7) |
| `make_profiles.m`, `sport_profile.m`, `use_friends_profiles.m`, `EV_*.mat` | Drive profiles |
| `run_mode.m`, `export_timeseries.m` | Run the simulation, export CSVs |
| `vehicle_analysis.m` | Vehicle power demand analysis |
| `udp_stream.m` | Streams pack data to Python over UDP |

**Simulation data** (inputs to everything): `Eco_timeseries.csv`, `Normal_timeseries.csv`, `Sport_timeseries.csv`
Columns: `Time_s, Voltage_V, Current_A, Temp_degC, SOC_pct, Speed_ms` (pack level, 181 rows, 10 s steps).

**Python (current)**

| Script | Does | Writes to |
|---|---|---|
| `bms_pipeline_v2.py` | Adaptive BMS, all modes, 3 cases | `bms\results\` |
| `shap_lime.py` | Random Forest SOC on LG HG2 + SHAP + LIME | `bms\` |
| `knn_imputation.py` | Sensor-dropout benchmark | `bms\results\imputation\` |
| `soh_nasa.py` | SOH models on NASA + SHAP | `bms\results\soh\` |
| `export_streams.py` | Makes `*_fresh_stream.csv` / `*_aged_stream.csv` for UDP | `C:\ESS\` |
| `udp_receiver.py` | Runs the BMS live on UDP packets | `bms\results\live\` |
| `dashboard.py` | Streamlit dashboard | reads all of the above |

**Legacy, do not use for results:** `bms\bms_pipeline.py`, `aged_pipeline.py`, `Eco_bms.csv`, `Normal_bms.csv`, `Sport_bms.csv`, `bms\*_aged_bms.csv`, `workspace_backup.mat`.

---

## 5. How to run (and what you should see)

Run everything from `C:\ESS` in a terminal (`cd C:\ESS`). Each line below lists the numbers to check against.

```
python bms_pipeline_v2.py
```
Prints a 9-row summary. Expect Sport Aged-adaptive SOC RMSE 0.483 %, R0 20.34 mΩ, SOH 69.2 %.

```
python shap_lime.py
```
Expect `RF RMSE on LG HG2: 1.720%`, Avg_Voltage on top of the feature table.

```
python knn_imputation.py
```
Expect burst Current_A Hybrid 7.4999 vs Linear 8.8965 (15.7 %).

```
python soh_nasa.py
```
Expect MEAN Linear (EVDT only) RMSE 2.352.

```
streamlit run dashboard.py
```
Opens http://localhost:8501. The yellow `use_container_width` warnings are harmless.

**Live UDP demo** (needs two VS Code terminals + MATLAB):
1. Terminal 1: `streamlit run dashboard.py`, open the 📡 Live UDP tab
2. Terminal 2: `python export_streams.py` (only once), then `python udp_receiver.py`, and wait for `Listening on 127.0.0.1:5005`
3. MATLAB: `cd C:\ESS` then `udp_stream`

Mode, fresh/aged and speed are set at the top of `udp_stream.m`.

---

## 6. Results

### Adaptive BMS (simulated pack, ageing at t = 300 s)

| Mode | Static SOC RMSE | Adaptive SOC RMSE | Reduction | Detection delay | R0 est. (true 20 mΩ) | Capacity est. | SOH |
|---|---|---|---|---|---|---|---|
| Eco | 0.118 % | 0.070 % | 41 % | 190 s | 20.93 mΩ | not updated* | 83.8 % |
| Normal | 0.285 % | 0.175 % | 39 % | 250 s | 19.94 mΩ | not updated* | 82.7 % |
| Sport | 2.034 % | 0.483 % | 76 % | 0 s | 20.34 mΩ | 3.497 Ah (true 3.594) | 69.2 % (true ≈ 71) |

Zero false alarms on all fresh runs and before t = 300 s.
*Capacity is only re-estimated after ≥ 3 % SOC change since drift (minimum-excitation rule). Eco and Normal don't drain enough.

### ML SOC on LG HG2 (Random Forest, 5,000 samples)

RMSE 1.72 %. Feature ranking (mean |SHAP|): Avg_Voltage 0.274, Avg_Current 0.028, Temperature 0.020, Voltage 0.018, Current 0.004. Inputs are normalised 0–1.

### ML SOH on NASA (leave-one-battery-out)

| Model | Mean RMSE | Mean R² |
|---|---|---|
| Linear, EVDT only | 2.35 % | 0.939 |
| Linear, all 4 indicators | 2.69 % | 0.917 |
| Random Forest, all 4 | 3.25 % | 0.876 |

Per cell (Linear EVDT): B0005 2.43, B0006 4.44, B0007 1.43, B0018 1.11 %.
EVDT = time for voltage to fall from 3.8 V to 3.5 V during discharge (SHAP 7.6, more than 5× the next feature).

### Imputation (averaged over modes, 5–20 % dropouts, 20 trials)

| Dropout | Current: Linear | Current: Hybrid | Improvement |
|---|---|---|---|
| Burst (3–6 in a row) | 8.90 A | 7.50 A | 15.7 % |
| Random | 5.28 A | 5.24 A | 0.8 % |

Plain KNN (the PPT's method) was worse than linear on every signal. Linear is best for voltage, SOC and speed.

### UDP bridge (Sport, aged, 20× real time)

181/181 packets, 0 % loss, p95 latency 0.79 ms, max 5.06 ms, BMS step 0.61 ms mean. Live result matches the offline run exactly.

---

## 7. Known issues and traps (read this)

1. **The first pipeline was broken.** `bms\bms_pipeline.py` fed pack voltage (408 V) into a single-cell model (4.2 V), so SOC was stuck at 100 % and the drift detector never started (it needed more than 5 baseline samples, got exactly 5). **The old numbers 1.013 % / 2.052 % / 8.699 % and "0 drifts" are invalid.** Never use them.
2. **The `.m` file's OCV table is a placeholder.** The simulated cell's real OCV is about 3× steeper near full charge, so `bms_pipeline_v2.py` fits the OCV curve from the fresh simulation data instead.
3. **Temperature is constant at 25 °C** in every mode. The thermal path isn't exercised. Don't claim thermal results.
4. **The planning document doesn't match the actual model.** It says 3.0 Ah cells / 90 Ah pack (actual: 4.493 Ah / ≈ 134.8 Ah), 65.3 mΩ pack resistance (actual: 10 mΩ per cell ≈ 32.7 mΩ pack), and Sport heating to 45–52 °C (actual: 25 °C). It also says 7 modules of 14S30P, but `setup_battery_component.m` defines a 7S30P module (so 14 modules). **Check this in Simulink before writing it in the paper.**
5. **PPT slides have placeholder numbers** (SOC 82 %, SOH 96 %, SHAP bars 0.45 / 0.25 / 0.18, "Resistance" and "Cycle Count" features). Replace with real figures.
6. **`shap_lime.py` uses a random train/test split** on time-series data, so its 1.72 % is a bit optimistic. Fix: test on the separate `Test` folder of the LG HG2 dataset.
7. **Negative latency** in the UDP summary: MATLAB and Python use different clock calls. Report p95 / max, not the mean.
8. **Random Forest can't extrapolate.** On B0006 it flattens below ~65 % SOH. This is a discussion point, not a bug.
9. **SOC errors are optimistic** because the BMS model closely matches the simulated cell, and the drive cycles only cover a narrow SOC window (Eco 100 → 98 %, Sport 100 → 85 %).
10. **Sport's fresh RMSE (0.507 %) is higher than Eco's** because the 3rd-order OCV fit has a few mV of error over Sport's wider range.

**Workflow traps:** code goes in the editor tab, commands go in the terminal. Always `cd C:\ESS` first. Check the tab has no ● (unsaved) before running. If Python complains about indentation, replace the whole file instead of patching lines.

---

## 8. Next steps

### A. GitHub clean-up (5 min, pending)
Removes clutter from GitHub only; local files stay so everything still runs.
```
git rm -r --cached "SMART BMS ESS"
git rm --cached aged_pipeline.py bms/bms_pipeline.py workspace_backup.mat
git rm --cached "*_bms.csv" "*_stream.csv"
```
Add to `.gitignore`:
```
# Unused / legacy / auto-generated
SMART BMS ESS/
aged_pipeline.py
bms/bms_pipeline.py
*_bms.csv
*_stream.csv
workspace_backup.mat
```
Delete the "Legacy" paragraph from `README.md`, then:
```
git add .gitignore README.md
git commit -m "Clean up: remove legacy and generated files"
git push
```

### B. Paper (main remaining task)
Fixes planned: references, block diagram, discussion, rewrite in own words.
- Replace every old number (§7.1) with §6 results.
- Use real figures (§10), not PPT placeholders.
- State limitations (§7.3, 7.6, 7.9) in the Discussion.
- Mention the design choices: noise (2 mV, 20 mA per cell), baseline 180 s, threshold 3.5, FFRLS λ = 0.95, capacity minimum-excitation 3 %, imputation MIN_GAP = 3.
- Dashboard is Streamlit, not Flask (the PPT says Flask).

### C. After the deadline (optional)
- Reorganise into folders (`simulink/`, `python/`, `results/`, `legacy/`) and switch scripts to relative paths. Not before: the Simulink library and all scripts depend on `C:\ESS`.
- Fix the `shap_lime.py` split (§7.6).
- Add dial gauges to the dashboard.

---

## 9. Paper checklist

- [ ] Block diagram matches §1 flow
- [ ] Pack spec: 98S30P, P45B 4.493 Ah, ≈ 408 V full, ≈ 134.8 Ah; module config verified (§7.4)
- [ ] Results tables from §6
- [ ] Figures from §10, captions say "normalised inputs" for LG HG2 SHAP/LIME
- [ ] Limitations from §7
- [ ] No old numbers (1.013 / 2.052 / 8.699 / "0 drifts")
- [ ] References for: LG HG2 (McMaster), NASA PCoE, Mahalanobis distance, FFRLS, SHAP, LIME, KNN imputation
- [ ] Rewritten in own words

---

## 10. Figures for the paper

| Figure | File |
|---|---|
| Aged-pack comparison (SOC, drift, R0) | `bms\results\Sport_aged_comparison.png` (also Eco, Normal) |
| OCV curve fit | `bms\results\ocv_fit.png` |
| SHAP summary, SOC (LG HG2) | `bms\shap_summary.png` |
| SHAP bar, SOC | `bms\shap_bar.png` |
| LIME explanation | `bms\lime_explanation.png` |
| SOH predictions, 4 cells | `bms\results\soh\soh_predictions.png` |
| SHAP summary, SOH | `bms\results\soh\soh_shap_summary.png` |
| Imputation example | `bms\results\imputation\imputation_example_sport_current.png` |
| Imputation RMSE grid | `bms\results\imputation\imputation_rmse.png` |
| Dashboard | Screenshot: Live monitor tab, Sport + Aged |
| Live UDP | Screenshot: 📡 Live UDP tab after a stream |

---

## 11. Working together on the repo

Before editing anything: `git pull`
After editing: `git add .` → `git commit -m "what you changed"` → `git push`

Don't both edit the same file at the same time. If you change a script, re-run it and check the numbers in §5 still match before pushing.
