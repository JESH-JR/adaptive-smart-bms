# CHANGELOG – ESS Project v2 (Drift-gated adaptive BMS)

The final paper is `05_report/ESS_BMS_Paper_final.pdf` (Dec 2026, kept locally). Code up to the second revision (22 Nov 2026) is in this project; analyses added after that are listed under *Missing upgrades*.

| Date | Area | Change | Status |
|---|---|---|---|
| 07 Dec | Folders | Reorganised `C:\ESS` into `ESS_Project_v2/` following the RET project layout: model → `01_model`, model backups → `01_model/_archive`, MATLAB/Python scripts → `02_scripts/{matlab,python}`, Simulink CSV exports / UDP streams / drive profiles / datasets → `03_data`, all outputs → `04_results/<experiment>`, paper + drafts + slides → `05_report`, handover → `06_admin`, initial material (`SMART BMS ESS`) → `07_uploads`, legacy v1 pipeline → `00_ARCHIVE_submitted/early_versions`, caches and empty folders → `C:\ESS\_to_delete` | Done |
| 07 Dec | Scripts | Hard-coded `C:\ESS` paths replaced by paths relative to the project root. Added `setup_paths.m` | Done |
| 07 Dec | Git | Fresh single-commit history pushed to `JESH-JR/adaptive-smart-bms` (old history held BASE_PAPER.pdf, JCCI_Manuscript.pdf, NASA .mat files); repository made public. Old `.git` kept in `C:\ESS\_to_delete\old_git_history` | Done |
| 07 Dec | Merge | Merged Priyadharshan's repo `Priyadharshan-G/adaptive-smart-bms-code` (commit c1b05ce, 22 Nov 2026, 378 files): NCR and LFP models + libraries → `01_model`; `bms_robustness.py`, `bms_revision2.py`, `make_paper_figures.py`, `make_extra_figures.py`, `live_udp.py`, `dashboard_v2.py`, `tools/`, `.streamlit/`, `requirements.txt` → `02_scripts/python`; `run_pack.m`, `build_new_packs.m`, `build_lfp_pack.m`, `apply_cell_part.m`, `export_LFP_results_SAVE_FIGURES.m`, `udp_stream_pack.m` → `02_scripts/matlab`; pack exports and streams → `03_data/packs`; P45B robustness / revision2 / paper_figures / imputation_can / imputation_sensors → `04_results`; pack results and reports → `04_results/packs/<tag>`. `bms_pipeline_v2.py` and `knn_imputation.py` replaced by his pack-aware versions. Files identical to ours were not duplicated; our `live_udp` results (26 Oct) are newer and were kept. His `LICENSE` (MIT, his name) was not copied | Done |
| 07 Dec | Merge | Added `02_scripts/python/ess_paths.py` and routed every script through it (ESS_BASE pack folders → `ESS_PACK`/`ESS_OCV`/`ESS_TAG`; `ESS_ROOT`, `ESS_RESULTS` overrides). MATLAB pack scripts write to `03_data/packs` and `04_results/packs`; `run_pack('P45B')` writes to `P45B_rerun` so the paper exports are never overwritten | Done |
| 07 Dec | Check | Re-ran `bms_pipeline_v2.py` for P45B, NCR, LFP (PCHIP) and LFP (polynomial) into a scratch folder: all four `summary.csv` identical to the stored results. `cross_pack.json`, `NCR_results_tables.xlsx` and `table_pack_response.csv` rebuilt identically. All 113 files `dashboard_v2.py` reads were found. MATLAB scripts not yet run in MATLAB | Done |
| – | Git | Commit the merge and push to GitHub | TODO |

## Paper sections and where the code is

| Paper section | Content | Status |
|---|---|---|
| IV-E, VI-F | Two-of-three persistence rule | `bms_revision2.py` (detector_redesign) |
| IV-F, VI-K | 10 % SOC span guard, capacity forgetting | `bms_revision2.py` (capacity_guard), `bms_robustness.py` |
| IV-H, VI-K | Independent table plant, four chained cycles | `bms_robustness.py` |
| V-C, VI-C | 30 seeds, ungated baseline, ramp ageing, paired Wilcoxon tests | `bms_robustness.py`, `bms_revision2.py` |
| VI-D, VI-E | Healthy-pack SOH distribution, threshold sweep | `bms_revision2.py`, `bms_robustness.py` |
| VI-M, VI-O | SOH split, current offset, SOH weights | `bms_revision2.py`, `bms_robustness.py` |
| VI-R | Imputation on BMS-accessible signals (CAN) | `knn_imputation.py --can` |
| VII-A–E, G | NCR and LFP packs, models, tables, reports | `01_model`, `run_pack.m`, `tools/` |
| VI-G | Detector sensitivity (baseline length, noise ×0.5/×2) | **Missing** |
| VI-H | Held-out check of the detector settings | **Missing** |
| VI-I, VI-J | Nonlinear ageing; independent R/Q profiles | **Missing** |
| VI-L | Starting temperature, cooling, temperature-aware reference | **Missing** |
| VI-N | λ / L / blend-factor sensitivity, R0 RMS error | **Missing** |
| VI-P | `lg_hg2_blocked_validation.py` (blocked, leave-one-segment-out) | **Missing** |
| VI-R | Imputation K / burst-length sweep and effect on the BMS | **Missing** |
| VI-T | Sample interval and stale samples | **Missing** |
| VI-U, VI-V | VFF-RLS; EKF and UKF observers | **Missing** |
| VI-W | WLTC / UDDS / HWFET, regenerative braking, extra mass, supplementary files | **Missing** |
| VI-X, VI-Y | Cell-to-cell variation; second-order RC | **Missing** |
| VII-F | LFP remedies: 1 % OCV table, slope-scaled gain, banded baseline | **Missing** |
| Figs. 1–18 | Final figure set (paper_figures has the revision-2 subset) | Partly |
| – | LaTeX / Overleaf source of the paper | **Missing** |
