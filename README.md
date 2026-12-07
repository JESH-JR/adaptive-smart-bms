# Drift-Gated Adaptive BMS for EV Battery Packs

**Internal resistance drift detection and adaptive online recalibration for EV battery management systems.** MATLAB/Simulink 98S30P Molicel P45B pack (47.6 kWh) driven through Eco, Normal and Sport cycles; a Python BMS that estimates SOC and SOH, detects ageing with a Mahalanobis test, recalibrates R0 and capacity online, and explains its learned estimators with SHAP and LIME.

![MATLAB](https://img.shields.io/badge/MATLAB-R2025a-orange) ![Simulink](https://img.shields.io/badge/Simulink-Simscape%20Battery-blue) ![Python](https://img.shields.io/badge/Python-3.12-green)

> Course project, **23EEE332 Energy Storage Systems**, Department of EEE, Amrita School of Engineering, Coimbatore. Extended into a journal paper (under review, *Journal of Energy Storage*).

---

## Team

Bakkiyaraj P, Jeshnu Pranav G, Saarvesh R, Priyadharshan G

**Guide:** Dr. D. Kavitha

---

## System overview

```
Simulink 98S30P P45B pack (Eco / Normal / Sport, 1800 s, 10 s samples)
        │  CSV export  or  live UDP (127.0.0.1:5005)
        ▼
Python adaptive BMS (bms_pipeline_v2.py)
   1. Pack → cell scaling (V / 98, I / 30), sensor noise
   2. OCV–SOC curve identified from the fresh run
   3. SOC = Coulomb counting + OCV correction (L = 0.2)
   4. Mahalanobis drift detection (180 s baseline, τ = 3.5)
   5. FFRLS recalibration of R0 (λ = 0.95), capacity from rest points
   6. Monotonic SOH = 0.7 Q/Qn + 0.3 R0,n/R0
        ├── KNN imputation of sensor dropouts      (knn_imputation.py)
        ├── ML SOC + SHAP/LIME on LG HG2            (shap_lime.py)
        ├── ML SOH + SHAP on NASA cells             (soh_nasa.py)
        ▼
Streamlit dashboard (dashboard.py)
```

| Item | Value |
|---|---|
| Cell | Molicel P45B (21700), 4.493 Ah |
| Pack | 98S30P, 2940 cells, 134.8 Ah, 47.6 kWh, 408.5 V full |
| Vehicle | 985.8 kg, Cd 0.39, A 2.153 m², η 0.90, no regeneration |
| Sensor noise | 2 mV, 20 mA per cell |
| Ageing test | R0 × 2 and capacity −20 % at t = 300 s (step or ramp) |

---

## Results

**Code in this folder (end-semester version, single seed 42):**

| Experiment | Result |
|---|---|
| Adaptive vs static SOC RMSE, aged pack | Eco 0.118 → 0.070 %, Normal 0.285 → 0.175 %, Sport 2.034 → 0.483 % |
| R0 tracking (true 20 mΩ) | 20.93 / 19.94 / 20.34 mΩ |
| ML SOC, LG HG2 (RF, random split) | RMSE 1.72 % |
| ML SOH, NASA, leave-one-cell-out | Linear on EVDT: 2.35 % RMSE, R² 0.939 |
| Burst-dropout current imputation | Hybrid KNN 15.7 % lower RMSE than linear |
| MATLAB → Python UDP | 181/181 packets, p95 latency 0.79 ms |

**Final paper (`05_report/ESS_BMS_Paper_final.pdf`, 30 seeds, independent table plant):** recalibration cut SOC RMSE vs a static BMS by 22–69 % after step ageing; the two-of-three persistence rule gave 2.2 % false alarms and 96.7 % detection. The code for those upgrades is **not yet in this folder**; see the TODO list in [`CHANGELOG.md`](CHANGELOG.md).

---

## Repository structure

```
├── 00_ARCHIVE_submitted/     legacy v1 pipeline (broken, do not use) and the initial model
├── 01_model/                 ESSSimulation.slx, P45B_98S30P_Library_lib.slx, +P45B_98S30P_Library/
│   └── _archive/             ESSSimulation.slx.original, library zip
├── 02_scripts/
│   ├── matlab/               drive profiles, run_mode, export_timeseries, vehicle_analysis, udp_stream
│   └── python/               bms_pipeline_v2, shap_lime, soh_nasa, knn_imputation, UDP receiver, dashboard
├── 03_data/
│   ├── simulink_exports/     Eco/Normal/Sport_timeseries.csv (input to every Python script)
│   ├── udp_streams/          *_fresh_stream.csv, *_aged_stream.csv
│   ├── drive_profiles/       EV_DriveProfiles.mat (Signal Editor), EV_1800s_SyntheticDriveProfiles.mat
│   └── datasets/             LG HG2, NASA PCoE, … (not in git, > 1 GB)
├── 04_results/               simulink_pack, adaptive_bms, xai_soc_lghg2, soh_nasa, imputation, live_udp, figures_final
├── 05_report/                final paper PDF, earlier drafts, end-sem presentation
├── 06_admin/                 HANDOVER_endsem.md (end-sem handover notes)
├── 07_uploads/               base paper, manuscript, planning report and data received at the start
├── CHANGELOG.md
└── setup_paths.m             sets MATLAB paths and cd's into 01_model
```

All scripts find files relative to this folder. Python scripts can be overridden with the environment variable `ESS_BASE`.

---

## How to run

**Requirements:** MATLAB **R2025a** with Simulink and Simscape Battery; Python 3.12.

```
pip install numpy pandas scipy scikit-learn matplotlib shap lime streamlit plotly
```

Datasets: extract `03_data/datasets.zip` into `03_data/datasets/`. Scripts expect `03_data/datasets/datasets/nasa/B00xx.mat` and `03_data/datasets/lg_hg2_data/Train/TRAIN_LGHG2@n10degC_to_25degC_Norm_5Inputs.mat`.

**MATLAB (pack simulation):**

```matlab
cd <ESS_Project_v2>
setup_paths
run_mode            % one mode (set mode at the top) -> 04_results/simulink_pack
export_timeseries   % all modes -> 03_data/simulink_exports
```

**Python (BMS and learned estimators):**

```
cd ESS_Project_v2/02_scripts/python
python bms_pipeline_v2.py      # -> 04_results/adaptive_bms
python shap_lime.py            # -> 04_results/xai_soc_lghg2
python knn_imputation.py       # -> 04_results/imputation
python soh_nasa.py             # -> 04_results/soh_nasa
streamlit run dashboard.py
```

**Live demo:** `streamlit run dashboard.py` (Live UDP tab) → `python export_streams.py` (once) → `python udp_receiver.py` → in MATLAB: `setup_paths`, then `udp_stream`.

---

## Limitations

- All results are simulated; no measured battery data were used to evaluate the BMS.
- The custom drive cycles use a narrow SOC window, so capacity is identifiable only in deep discharge.
- The method does not transfer to LFP cells without a finer OCV table (flat voltage plateau).
- Ageing is imposed numerically and compresses months of degradation into one run.

---

## Data sources

- LG 18650HG2 Li-ion battery data, P. Kollmeyer et al., McMaster University (Mendeley Data, doi:10.17632/cp3473x7xv.3)
- NASA Ames Prognostics Center of Excellence battery data set (B. Saha and K. Goebel)
