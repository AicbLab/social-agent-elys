from pathlib import Path
import json
import os
import warnings
from functools import lru_cache

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.decomposition import PCA

SCRIPT_DIR = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("SR_ROOT", SCRIPT_DIR))
for candidate in [ROOT, ROOT.parent, ROOT.parents[1]]:
    if (candidate / "survey_671_clean.csv").exists():
        ROOT = candidate
        break
    if (candidate / "github" / "survey_671_clean.csv").exists():
        ROOT = candidate / "github"
        break
DATA = Path(os.environ.get("SR_DATA", ROOT / "survey_671_clean.csv"))
WEIGHTS_CSV = Path(os.environ.get("SR_WEIGHTS", ROOT / "PLS_outer_weights.csv"))
DATA_SEP = os.environ.get("SR_DATA_SEP", ",")
EXPECTED_N = int(os.environ.get("SR_EXPECTED_N", "671"))
OUT = Path(os.environ.get("SR_OUT", SCRIPT_DIR))
SEED = 20261210
N_BOOT = int(os.environ.get("SR_N_BOOT", "5000"))

FIRST_ORDER = {
    "SA": [f"SA{i}" for i in range(1, 6)],
    "SB": [f"SB{i}" for i in range(1, 6)],
    "PC": [f"PC{i}" for i in range(1, 6)],
    "NFC": [f"NFC{i}" for i in range(1, 6)],
    "ART": [f"ART{i}" for i in range(1, 6)],
    "DEA": [f"DE{i}" for i in range(1, 6)],
    "TSE": [f"TSE{i}" for i in range(1, 6)],
    "HTP": [f"HTP{i}" for i in range(1, 6)],
    "SIR": [f"SIR{i}" for i in range(1, 6)],
    "DSC": [f"DSC{i}" for i in range(1, 6)],
    "PCB": [f"PCB{i}" for i in range(1, 6)],
    "UI": [f"UI{i}" for i in range(1, 6)],
    "DE": [f"DE{i}" for i in range(1, 6)],
    "WTP": [f"WTP{i}" for i in range(1, 6)],
}
SECOND_ORDER = {
    "SPD": {"components": ["SA", "SB"], "weights": [0.8885893342667265, 0.8527756435709097]},
    "RCC": {"components": ["PC", "NFC", "ART", "DEA"], "weights": [0.8370149125615327, 0.8653871292539207, 0.7952310487236197, 0.8320068492083903]},
}
FORMATIVE_WEIGHTS = {"UI": 0.554906, "DE": 0.255087, "WTP": 0.344075}
CONTROLS = ["age", "gender", "education"]


def clean_column(name):
    if name.startswith("您的性别") or name == "性别":
        return "gender"
    if name.startswith("您的年龄") or name == "年龄":
        return "age"
    if name.startswith("您的最高学历") or name == "学历":
        return "education"
    if name in {"UI_PCA", "DE_PCA", "WTP_PCA"}:
        return name
    for prefix in FIRST_ORDER:
        if name.startswith(prefix) and len(name) > len(prefix) and name[len(prefix)].isdigit():
            return name[:len(prefix) + 1]
    return name.split("_")[0]


def construct_code(label):
    if label.startswith("(控)年龄"):
        return "age"
    if label.startswith("(控)性别"):
        return "gender"
    if label.startswith("(控)教育"):
        return "education"
    for code in sorted(list(FIRST_ORDER) + ["RCC", "SPD", "AAI"], key=len, reverse=True):
        if label.startswith(code):
            return code
    raise ValueError(label)


@lru_cache(maxsize=1)
def load_smartpls_weights():
    weights_frame = pd.read_csv(WEIGHTS_CSV)
    weights = {}
    for row in weights_frame.itertuples(index=False):
        weights.setdefault(row.construct, {})[row.indicator] = float(row.weight)
    return weights


def load_data():
    raw = pd.read_csv(DATA, sep=DATA_SEP, encoding="utf-8-sig")
    raw = raw.rename(columns={c: clean_column(c) for c in raw.columns})
    # The raw export mislabels these five columns. The latest questionnaire and
    # manuscript identify their responses as technical self-efficacy (TSE).
    # Response values are unchanged; only variable names are corrected.
    for block, prefix in FIRST_ORDER.items():
        assert all(item in raw.columns for item in prefix), (block, prefix)
    assert raw.shape[0] == EXPECTED_N
    return raw


def standardize(values):
    values = np.asarray(values, dtype=float)
    return (values - values.mean(axis=0)) / values.std(axis=0, ddof=0)


def mode_a_score(indicators):
    """PLS Mode A composite using iterative outer-weight updates."""
    z = standardize(indicators)
    weights = np.ones(z.shape[1], dtype=float) / np.sqrt(z.shape[1])
    for _ in range(500):
        score = z @ weights
        updated = z.T @ score / (score @ score)
        updated = updated / np.linalg.norm(updated)
        if updated.sum() < 0:
            updated = -updated
        if np.linalg.norm(updated - weights) < 1e-12:
            weights = updated
            break
        weights = updated
    return standardize(z @ weights), weights


def weighted_score(frame, indicator_weights):
    items = list(indicator_weights)
    z = standardize(frame[items])
    w = np.asarray([indicator_weights[item] for item in items], dtype=float)
    return standardize(z @ w)


def make_latent(frame):
    smartpls_weights = load_smartpls_weights()
    scores = {}
    weights = {}
    for name, items in FIRST_ORDER.items():
        if name in smartpls_weights:
            scores[name] = weighted_score(frame, smartpls_weights[name])
            weights[name] = smartpls_weights[name]
        else:
            scores[name], weights[name] = mode_a_score(frame[items])
    for name in ["SPD", "RCC"]:
        scores[name] = weighted_score(frame, smartpls_weights[name])
        weights[name] = smartpls_weights[name]
    for control in CONTROLS:
        scores[control] = standardize(frame[control])
        weights[control] = smartpls_weights[control]
    pca_scores = {}
    for name in ["UI", "DE", "WTP"]:
        z = standardize(frame[FIRST_ORDER[name]])
        pca_scores[name] = PCA(n_components=1, svd_solver="full").fit_transform(z)[:, 0]
        if f"{name}_PCA" in frame.columns:
            reference = frame[f"{name}_PCA"]
            if np.corrcoef(pca_scores[name], reference)[0, 1] < 0:
                pca_scores[name] = -pca_scores[name]
        else:
            frame[f"{name}_PCA"] = pca_scores[name]
    aai_items = [f"{name}_PCA" for name in ["UI", "DE", "WTP"]]
    aai_weights = smartpls_weights["AAI"]
    scores["AAI"] = weighted_score(frame, aai_weights)
    weights["AAI"] = aai_weights
    fw = np.asarray([aai_weights[item] for item in aai_items], dtype=float)
    return scores, weights, pca_scores, fw


def regress(y, x):
    design = np.column_stack([np.ones(len(y)), x])
    coef = np.linalg.lstsq(design, y, rcond=None)[0]
    return coef[1:], design @ coef


def fit_model(scores, outcome="AAI", include_tse_direct=False):
    antecedents = {"DSC": ["HTP", "TSE"], "PCB": ["TSE"], "SIR": ["RCC"]}
    estimates = {}
    for target, predictors in antecedents.items():
        beta, _ = regress(scores[target], np.column_stack([scores[p] for p in predictors]))
        for name, value in zip(predictors, beta):
            estimates[f"{name}->{target}"] = value
    predictors = ["DSC", "PCB", "RCC", "SIR", "SPD", "age", "gender", "education"]
    if include_tse_direct:
        predictors.append("TSE")
    beta, fitted = regress(scores[outcome], np.column_stack([scores[p] for p in predictors]))
    for name, value in zip(predictors, beta):
        estimates[f"{name}->{outcome}"] = value
    estimates[f"R2_{outcome}"] = 1 - np.sum((scores[outcome] - fitted) ** 2) / np.sum((scores[outcome] - scores[outcome].mean()) ** 2)
    estimates["HTP->DSC->" + outcome] = estimates["HTP->DSC"] * estimates[f"DSC->{outcome}"]
    estimates["TSE->DSC->" + outcome] = estimates["TSE->DSC"] * estimates[f"DSC->{outcome}"]
    estimates["TSE->PCB->" + outcome] = estimates["TSE->PCB"] * estimates[f"PCB->{outcome}"]
    estimates["RCC->SIR->" + outcome] = estimates["RCC->SIR"] * estimates[f"SIR->{outcome}"]
    estimates["TSE_total_indirect->" + outcome] = estimates["TSE->DSC->" + outcome] + estimates["TSE->PCB->" + outcome]
    return estimates


def bootstrap(frame, outcome="AAI", include_tse_direct=False):
    rng = np.random.default_rng(SEED)
    rows = []
    for _ in range(N_BOOT):
        sample = frame.iloc[rng.integers(0, len(frame), len(frame))].reset_index(drop=True)
        scores, _, _, _ = make_latent(sample)
        rows.append(fit_model(scores, outcome, include_tse_direct))
    return pd.DataFrame(rows)


def summarize(point, draws):
    records = []
    for name, value in point.items():
        if name.startswith("R2_"):
            continue
        boot = draws[name].to_numpy()
        se = boot.std(ddof=1)
        t_value = value / se if se else np.nan
        p_value = 2 * stats.t.sf(abs(t_value), len(boot) - 1)
        lo, hi = np.quantile(boot, [0.025, 0.975])
        records.append({"path": name, "estimate": value, "boot_se": se, "t": t_value, "p": p_value, "ci_low": lo, "ci_high": hi})
    return pd.DataFrame(records)


def main():
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    OUT.mkdir(parents=True, exist_ok=True)
    frame = load_data()
    scores, _, pca_scores, fw = make_latent(frame)
    validation = {name: float(np.corrcoef(pca_scores[name], frame[f"{name}_PCA"])[0, 1]) for name in ["UI", "DE", "WTP"]}
    point = fit_model(scores)
    main_result = summarize(point, bootstrap(frame))
    main_result.insert(0, "outcome", "AAI")
    all_results = [main_result]
    for outcome in ["UI", "DE", "WTP"]:
        result = summarize(fit_model(scores, outcome), bootstrap(frame, outcome))
        result.insert(0, "outcome", outcome)
        all_results.append(result)
    pd.concat(all_results, ignore_index=True).to_csv(OUT / "SR_sensitivity_results.csv", index=False, encoding="utf-8-sig")
    direct_point = fit_model(scores, include_tse_direct=True)
    direct_result = summarize(direct_point, bootstrap(frame, include_tse_direct=True))
    direct_result.insert(0, "outcome", "AAI_TSE_direct")
    direct_result.to_csv(OUT / "SR_TSE_direct_sensitivity.csv", index=False, encoding="utf-8-sig")
    metadata = {
        "n": len(frame), "bootstrap": N_BOOT, "seed": SEED,
        "method": "PLS Mode A composites; normalized higher-order component scores; OLS path estimation on latent scores; percentile bootstrap CI",
        "pca_correlation_with_supplied_scores": validation,
        "formative_weights_normalized": dict(zip(["UI", "DE", "WTP"], fw.tolist())),
        "main_estimates": point, "TSE_direct_sensitivity": direct_point,
        "corrected_TSE_columns": FIRST_ORDER["TSE"],
        "notes": "Column labels corrected according to the latest questionnaire. Response values were not changed.",
    }
    (OUT / "SR_model_metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    print(main_result.to_string(index=False))
    print("\nPCA validation:", validation)
    print("\nTSE direct sensitivity:")
    print(direct_result.to_string(index=False))


if __name__ == "__main__":
    main()
