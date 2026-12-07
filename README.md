# Drift-Gated Adaptive BMS for EV Battery Packs

**Internal resistance drift detection and adaptive online recalibration for EV battery management systems.** MATLAB/Simulink 98S30P Molicel P45B pack (47.6 kWh) driven through Eco, Normal and Sport cycles; a Python BMS that estimates SOC and SOH, detects ageing with a Mahalanobis test confirmed by a two-of-three persistence rule, recalibrates R0 and capacity online, and explains its learned estimators with SHAP and LIME. The same BMS is rerun, unchanged, on a Panasonic NCR18650BD pack and an A123 LFP pack.

![MATLAB](https://img.shields.io/badge/MATLAB-R2025a-orange) ![Simulink](https://img.shields.io/badge/Simulink-Simscape%20Battery-blue) ![Python](https://img.shields.io/badge/Python-3.12-green)

> Course project, **23EEE332 Energy Storage Systems**, Department of EEE, Amrita School of Engineering, Coimbatore. Extended into a journal paper (under review, *Journal of Energy Storage*).

---

## Team

Bakkiyaraj P, Jeshnu Pranav G, Saarvesh R, Priyadharshan G

**Guide:** Dr. D. Kavitha

---

## System overview

```
Simulink pack (P45B 98S30P | NCR 98S45P | LFP 108S57P), Eco / Normal / Sport, 1800 s, 10 s samples
        │  CSV export  or  live UDP (127.0.0.1:5005)
        ▼
Python adaptive BMS (bms_pipeline_v2.py)
   1. Pack → cell scaling, sensor noise (2 mV, 20 mA)
   2. OCV–SOC curve identified from the fresh run (cubic, or PCHIP for LFP)
   3. SOC = Coulomb counting + OCV correction (L = 0.2)
   4. Mahalanobis drift detection (180 s baseline, τ = 3.5, 2-of-3 persistence)
   5. FFRLS recalibration of R0 (λ = 0.95), capacity from rest points (10 % SOC span guard)
   6. Monotonic SOH = 0.7 Q/Qn + 0.3 R0,n/R0
        ├── 30-seed evaluation, matched and independent table plant  (bms_robustness.py, bms_revision2.py)
        ├── KNN imputation of sensor dropouts                          (knn_imputation.py)
        ├── ML SOC + SHAP/LIME on LG HG2                               (shap_lime.py)
        ├── ML SOH + SHAP on NASA cells                                (soh_nasa.py)
        ▼
Streamlit dashboards (dashboard.py: P45B; dashboard_v2.py: three packs, live UDP)
```

| | P45B | NCR | LFP |
|---|---|---|---|
| Cell | Molicel P45B 21700 | Panasonic NCR18650BD | A123 ANR26650 |
| Pack | 98S30P, 47.6 kWh | 98S45P, 50.1 kWh | 108S57P, 47.5 kWh |
| Simulink model | `ESSSimulation.slx` | `ESSSimulation_NCR.slx` | `ESSSimulation_LFP.slx` |
| BMS nominal R0 | 10 mΩ | 47 mΩ | 15 mΩ |

---

## Results (30 seeds, from the files in `04_results`)

| | P45B | NCR | LFP |
|---|---|---|---|
| Matched plant, step ageing, Sport SOC RMSE static → gated | 2.004 → 0.552 % | 3.284 → 1.390 % | 39.56 → 10.55 % |
| Table plant, step ageing, reduction vs static (Eco/Normal/Sport) | 22 / 40 / 69 % | 65 / 74 / 88 % | 9 / 48 / 28 % |
| Capacity estimate error, Sport, step | +0.2 % | +0.2 % | +11.5 % |
| Detector 2-of-3, τ = 3.5: false alarm / detection | 2.2 / 96.7 % | 2.2 / 100 % | 81.1 / 66.7 % |

Learned estimators: RF SOC on LG HG2 1.72 % RMSE (random split); linear SOH on EVDT 2.35 % RMSE on unseen NASA cells. Imputation: gap-aware hybrid KNN lowers burst-dropout current error by 21 % with vehicle speed from CAN.

Some analyses of the final paper (`05_report`) are not in this repository yet; see the TODO list in [`CHANGELOG.md`](CHANGELOG.md).

---

## Repository structure

```
├── 00_ARCHIVE_submitted/     initial model from the planning stage
├── 01_model/                 Simulink models and Battery Builder libraries
│   ├── ESSSimulation.slx, P45B_98S30P_Library_lib.slx, +P45B_98S30P_Library/
│   ├── ESSSimulation_NCR.slx, NCR18650BD_98S45P_Library*, +NCR18650BD_98S45P_Library*/
│   ├── ESSSimulation_LFP.slx, ANR26650_108S57P_Library*, +ANR26650_108S57P_Library*/
│   └── _archive/             ESSSimulation.slx.original, library zip
├── 02_scripts/
│   ├── matlab/               drive profiles, run_mode / run_pack, export_timeseries, pack builders, UDP senders
│   └── python/               BMS, robustness and revision studies, figures, imputation, SOC/SOH models, dashboards
│       ├── ess_paths.py      every folder of the project in one place (packs, data, results)
│       └── tools/            per-pack tables, reports, cross-pack comparison, run_pack_analysis.sh
├── 03_data/
│   ├── simulink_exports/     P45B Eco/Normal/Sport_timeseries.csv
│   ├── udp_streams/          P45B *_fresh_stream.csv, *_aged_stream.csv
│   ├── packs/NCR, packs/LFP/ NCR and LFP exports and streams
│   ├── drive_profiles/       EV_DriveProfiles.mat (Signal Editor)
│   └── datasets/             LG HG2, NASA PCoE, … (not in git, > 1 GB)
├── 04_results/
│   ├── adaptive_bms/         P45B seed-42 runs, summary.csv, ocv_fit.png
│   ├── robustness/, revision2/   P45B 30-seed, table plant, detector rules, capacity guard, paired tests
│   ├── paper_figures/, imputation*/, soh_nasa/, xai_soc_lghg2/, live_udp/, simulink_pack/
│   └── packs/<NCR|LFP|LFP_polynomial_OCV>/   same layout per pack + report/ (tables, figures)
├── 05_report/                end-sem presentation (paper PDFs are kept locally)
├── 06_admin/                 end-sem handover notes, Priyadharshan's README of 22 Nov 2026
├── CHANGELOG.md
└── setup_paths.m             sets MATLAB paths and cd's into 01_model
```

Python finds every folder through `02_scripts/python/ess_paths.py`. The pack is chosen with `ESS_PACK` (`P45B` default, `NCR`, `LFP`) and the OCV fit with `ESS_OCV` (`poly` default, `pchip`). `ESS_ROOT` and `ESS_RESULTS` override the project root and the results folder, for example for a test run.

---

## How to run

**Requirements:** MATLAB **R2025a** with Simulink, Simscape and Simscape Battery; Python 3.12.

```
pip install -r 02_scripts/python/requirements.txt
```

Datasets: extract `03_data/datasets.zip` into `03_data/datasets/`.

**MATLAB:**

```matlab
cd <ESS_Project_v2>
setup_paths
export_timeseries      % P45B -> 03_data/simulink_exports
run_pack('NCR')        % NCR  -> 03_data/packs/NCR, 04_results/packs/NCR/simulink_pack
run_pack('LFP')
```

**Python** (from `02_scripts/python`):

```
python bms_pipeline_v2.py       # P45B seed-42 runs        -> 04_results/adaptive_bms
python bms_robustness.py        # 30 seeds, table plant    -> 04_results/robustness   (long)
python bms_revision2.py         # detector rules, capacity guard, paired tests -> 04_results/revision2
python make_paper_figures.py && python make_extra_figures.py
python knn_imputation.py --can  # -> 04_results/imputation_can
python shap_lime.py; python soh_nasa.py
bash tools/run_pack_analysis.sh NCR poly     # everything above for one pack (about 20 min)
bash tools/run_pack_analysis.sh LFP pchip
streamlit run dashboard_v2.py   # three packs, playback, live UDP
```

**Live demo:** `streamlit run dashboard_v2.py` → Live UDP tab → *Start listening* → *Send demo stream*, or in MATLAB `setup_paths`, then `udp_stream_pack`.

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
- Panasonic NCR18650BD and A123 ANR26650 cell data from the Simscape Battery part collection (MATLAB R2025a)
