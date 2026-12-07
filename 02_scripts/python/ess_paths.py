"""ess_paths.py - one place that knows where everything lives in ESS_Project_v2.

Packs and OCV variants are called "tags":
    P45B                 original Molicel P45B 98S30P pack (paper Sections IV-VI)
    NCR                  Panasonic NCR18650BD 98S45P            (Section VII)
    LFP                  A123 ANR26650 108S57P, PCHIP OCV fit    (Section VII)
    LFP_polynomial_OCV   same LFP pack with the paper's polynomial OCV (kept to show why it fails)

Data    : 03_data/simulink_exports (P45B)   or 03_data/packs/<tag>
Streams : 03_data/udp_streams      (P45B)   or 03_data/packs/<tag>
Results : 04_results/<sub>         (P45B)   or 04_results/packs/<tag>/<sub>
          sub ""  -> adaptive_bms (seed-42 runs, summary.csv, ocv_fit.png)
          "soh"   -> soh_nasa,  "live" -> live_udp,  others keep their name
          (robustness, revision2, paper_figures, imputation, imputation_can, ...)

The tag of the current run comes from ESS_TAG, or from ESS_PACK (+ ESS_OCV for LFP).
ESS_ROOT / ESS_RESULTS override the project root / results root (e.g. for test runs).
"""
import os

ROOT = os.environ.get("ESS_ROOT") or os.path.abspath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
MODEL_DIR = os.path.join(ROOT, "01_model")
DATA_DIR = os.path.join(ROOT, "03_data")
RESULTS_DIR = os.environ.get("ESS_RESULTS") or os.path.join(ROOT, "04_results")
PACKS_RESULTS = os.path.join(RESULTS_DIR, "packs")
XAI_DIR = os.path.join(RESULTS_DIR, "xai_soc_lghg2")

ALIASES = {"LFP_poly": "LFP_polynomial_OCV"}
_SUB = {"": "adaptive_bms", "soh": "soh_nasa", "live": "live_udp"}
_DATA_OF = {"LFP_polynomial_OCV": "LFP"}          # same Simulink exports as LFP


def tag_for(pack, ocv=None):
    """Folder tag for a pack and OCV fit (LFP + poly -> LFP_polynomial_OCV)."""
    pack = ALIASES.get(pack, pack)
    return "LFP_polynomial_OCV" if pack == "LFP" and (ocv or "poly") == "poly" else pack


def current_tag():
    return ALIASES.get(os.environ.get("ESS_TAG", ""), os.environ.get("ESS_TAG")) or \
        tag_for(os.environ.get("ESS_PACK", "P45B"), os.environ.get("ESS_OCV", "poly"))


def data_dir(tag):
    tag = ALIASES.get(tag, tag)
    return os.path.join(DATA_DIR, "simulink_exports") if tag == "P45B" else \
        os.path.join(DATA_DIR, "packs", _DATA_OF.get(tag, tag))


def stream_dir(tag):
    tag = ALIASES.get(tag, tag)
    return os.path.join(DATA_DIR, "udp_streams") if tag == "P45B" else data_dir(tag)


def results_root(tag):
    tag = ALIASES.get(tag, tag)
    return RESULTS_DIR if tag == "P45B" else os.path.join(PACKS_RESULTS, tag)


def results(tag, sub="", *rest):
    return os.path.join(results_root(tag), _SUB.get(sub, sub), *rest)


def report_dir(tag):
    return os.path.join(results_root(tag), "report")


def simulink_pack_dir(tag):
    return os.path.join(results_root(tag), "simulink_pack")


def model(slx):
    return os.path.join(MODEL_DIR, slx)
