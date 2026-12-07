# CHANGELOG – ESS Project v2 (Drift-gated adaptive BMS)

End-semester version (deadline 14 Oct 2026) is the code in `02_scripts/`. The final paper (`05_report/ESS_BMS_Paper_final.pdf`, Dec 2026) contains upgrades whose source is **not yet in this folder**; they are listed under *Missing upgrades*.

| Date | Area | Change | Status |
|---|---|---|---|
| 07 Dec | Folders | Reorganised `C:\ESS` into `ESS_Project_v2/` following the RET project layout: model → `01_model`, model backups → `01_model/_archive`, MATLAB/Python scripts → `02_scripts/{matlab,python}`, Simulink CSV exports / UDP streams / drive profiles / datasets → `03_data`, all outputs → `04_results/<experiment>`, paper + drafts + slides → `05_report`, handover → `06_admin`, initial material (`SMART BMS ESS`) → `07_uploads`, legacy v1 pipeline → `00_ARCHIVE_submitted/early_versions`, caches and empty folders → `C:\ESS\_to_delete` | Done |
| 07 Dec | Scripts | Hard-coded `C:\ESS` paths replaced by paths relative to the project root (Python: `BASE` from `__file__`, still overridable with `ESS_BASE`; MATLAB: `root` from `mfilename`). Outputs now go to `04_results/<experiment>`. Added `setup_paths.m` | Done, re-run once to confirm |
| 07 Dec | Docs | README rewritten for the new layout; `.gitignore` updated (`03_data/datasets/`, `07_uploads/`, legacy) | Done |
| 07 Dec | Git | `.git` moved with the project into `ESS_Project_v2`. Files show as renamed; review with `git status` and commit when ready | TODO |

## Missing upgrades (in the final paper, source not in this folder)

| Paper section | What is missing | Status |
|---|---|---|
| IV-E, VI-F | Two-of-three persistence rule on the Mahalanobis distance (code still has the single-sample test) | Missing |
| IV-F, VI-K | 10 % SOC span guard and capacity forgetting λQ = 0.97 (code uses the 3 % rule) | Missing |
| IV-H, VI-K | Independent table plant (101-point OCV and R(SOC,T) tables, power-balance solve, adiabatic thermal), four chained cycles | Missing |
| V-C, VI-C | 30-seed evaluation harness, paired Wilcoxon tests, confidence intervals, ungated-FFRLS baseline, ramp ageing | Missing |
| VI-D, VI-E, VI-G, VI-H | Healthy-pack SOH study, threshold sweeps, sensitivity study, held-out tuning of detector settings | Missing |
| VI-I, VI-J | Nonlinear ageing profiles and independent R/Q profiles | Missing |
| VI-L | Starting-temperature, cooling and temperature-aware reference study | Missing |
| VI-N, VI-O | λ / L / blend-factor sensitivity and SOH-weight study | Missing |
| VI-P | `lg_hg2_blocked_validation.py` (blocked and leave-one-segment-out validation) | Missing |
| VI-R | Imputation K / burst-length sweep and its effect on the BMS | Missing |
| VI-T | Sample interval and stale-sample study | Missing |
| VI-U, VI-V | VFF-RLS comparison; EKF and UKF observers | Missing |
| VI-W | WLTC / UDDS / HWFET traces, regenerative braking, extra vehicle mass | Missing |
| VI-X, VI-Y | Cell-to-cell variation (98 × 30 cells), second-order RC study | Missing |
| VII | Panasonic NCR18650BD 98S45P and A123 ANR26650 LFP 108S57P Simulink packs, their libraries, table plants, PCHIP OCV, LFP remedies (1 % table, slope-scaled gain, banded baseline) | Missing |
| Figs. 1–18 | Final paper figures and the script that makes them → `04_results/figures_final/` | Missing |
| – | LaTeX / Overleaf source of the paper → `05_report/` | Missing |
| VI-W | "Supplementary files" referenced under Table XXXIV | Missing |
