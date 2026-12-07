#!/bin/bash
# Full BMS analysis for one pack (30 seeds, table plant, detector, capacity guard, figures, imputation).
# usage: tools/run_pack_analysis.sh LFP|NCR [pchip|poly]
#   LFP results in the paper use pchip; NCR uses poly (the paper's cubic, eq. 5).
# Inputs : 03_data/packs/<PACK>/{Eco,Normal,Sport}_timeseries.csv + the pack's .slx in 01_model
# Outputs: 04_results/packs/<tag>/   (tag = NCR, LFP, or LFP_polynomial_OCV for LFP+poly; about 20 min per pack)
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PACK=${1:?LFP or NCR}; OCV=${2:-poly}
cd "$ROOT"
unset ESS_TAG; export ESS_PACK="$PACK" ESS_OCV="$OCV" MPLBACKEND=Agg
python bms_pipeline_v2.py
python bms_robustness.py
python bms_revision2.py
python make_paper_figures.py
python make_extra_figures.py
python knn_imputation.py --can
echo "done: $(python -c 'import ess_paths as e; print(e.results_root(e.current_tag()))')"
