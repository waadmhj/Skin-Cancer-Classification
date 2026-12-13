"""Error analysis of the final model on the test split (ISIC 2024).

Answers: how uncertain is the test score, and which cancers does the model miss?

Inputs
  --predictions  CSV with isic_id and the model risk (final_risk output) for the test lesions
  --metadata     ISIC 2024 train-metadata.csv (diagnosis, hospital, site, size, age ...)
  --splits       data/ISIC2024/splits_patient_level.csv (to keep the test split)
Optional
  --features     test_features.csv (adds ugly_duckling_score etc. to the missed-vs-found table)

Outputs (in --out)
  test_summary.json      metrics with patient-level bootstrap 95% intervals, leave-one-patient-out checks
  per_hospital.csv       images, cancers, recall, false-alarm rate, ROC-AUC per hospital
  cancers_test.csv       every cancer in the test split: found or missed, how many benign score higher
  missed_vs_found.csv    medians / shares for missed and found cancers (exploratory, 56 cancers only)

Run:  python error_analysis.py --predictions test_predictions.csv --metadata train-metadata.csv
Results go to models/ISIC2024/test_error_analysis/ (small tables, fine for GitHub).
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.metrics import roc_auc_score

DEFAULT_THRESHOLD = 0.929815130274512  # models/ISIC2024/final_model_card.json


def find_project_root(start=None):
    start = Path.cwd() if start is None else Path(start)
    for folder in [start, *start.parents]:
        if (folder / "src").is_dir() and (folder / "data").is_dir():
            return folder
    return start


def pauc_80(y_true, y_score, min_tpr=0.80):
    """Partial AUC above 80% TPR, same function as in model_building.ipynb (range 0 to 0.20)."""
    max_fpr = 1 - min_tpr
    scaled = roc_auc_score(1 - np.asarray(y_true), -np.asarray(y_score), max_fpr=max_fpr)
    return 0.5 * max_fpr ** 2 + (max_fpr - 0.5 * max_fpr ** 2) / 0.5 * (scaled - 0.5)


def scores(y, risk, threshold):
    y, risk = np.asarray(y), np.asarray(risk)
    flagged = risk >= threshold
    tp, fn = int((flagged & (y == 1)).sum()), int((~flagged & (y == 1)).sum())
    fp, tn = int((flagged & (y == 0)).sum()), int((~flagged & (y == 0)).sum())
    return {
        "malignant": tp + fn, "found": tp, "missed": fn,
        "recall": tp / (tp + fn) if tp + fn else np.nan,
        "false_alarm_rate": fp / (fp + tn) if fp + tn else np.nan,
        "precision": tp / (tp + fp) if tp + fp else np.nan,
        "ROC-AUC": roc_auc_score(y, risk) if 0 < y.sum() < len(y) else np.nan,
        "pAUC": pauc_80(y, risk) if 0 < y.sum() < len(y) else np.nan,
    }


def patient_bootstrap(df, threshold, n_boot, seed=42):
    """Resample whole patients (a patient's lesions are not independent)."""
    rng = np.random.default_rng(seed)
    groups = [g.index.to_numpy() for _, g in df.groupby("patient_id")]
    y, risk = df["target"].to_numpy(), df["risk"].to_numpy()
    rows = []
    for _ in range(n_boot):
        idx = np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))])
        if y[idx].sum() == 0:
            continue
        rows.append(scores(y[idx], risk[idx], threshold))
    boot = pd.DataFrame(rows)
    keys = ["recall", "false_alarm_rate", "precision", "ROC-AUC", "pAUC"]
    return {k: [float(boot[k].quantile(0.025)), float(boot[k].quantile(0.975))] for k in keys}, len(boot)


def main():
    root = find_project_root()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--predictions", required=True)
    ap.add_argument("--metadata", required=True)
    ap.add_argument("--splits", default=str(root / "data" / "ISIC2024" / "splits_patient_level.csv"))
    ap.add_argument("--features", default=None)
    ap.add_argument("--risk-col", default="risk")
    ap.add_argument("--threshold", type=float, default=DEFAULT_THRESHOLD)
    ap.add_argument("--n-boot", type=int, default=1000)
    ap.add_argument("--out", default=str(root / "models" / "ISIC2024" / "test_error_analysis"))
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    splits = pd.read_csv(args.splits, usecols=["isic_id", "patient_id", "target", "split"])
    test = splits[splits["split"] == "test"].drop(columns="split")
    pred = pd.read_csv(args.predictions)[["isic_id", args.risk_col]].rename(columns={args.risk_col: "risk"})
    df = test.merge(pred, on="isic_id", how="left", validate="one_to_one")
    assert df["risk"].notna().all(), f"{df['risk'].isna().sum()} test lesions have no prediction"

    meta = pd.read_csv(args.metadata, low_memory=False)
    keep = [c for c in ["isic_id", "attribution", "anatom_site_general", "clin_size_long_diam_mm", "age_approx", "sex",
                        "iddx_full", "iddx_3", "tbp_lv_nevi_confidence"] if c in meta.columns]
    df = df.merge(meta[keep], on="isic_id", how="left")
    if args.features:
        extra = pd.read_csv(args.features)
        cols = [c for c in ["ugly_duckling_score", "hue_patient_z", "contrast_patient_z"] if c in extra.columns]
        df = df.merge(extra[["isic_id"] + cols], on="isic_id", how="left")
    df = df.reset_index(drop=True)
    df["patient_lesions"] = df.groupby("patient_id")["isic_id"].transform("size")
    df["patient_malignant"] = df.groupby("patient_id")["target"].transform("sum")

    # ---- 1. headline metrics with patient-level intervals ----
    point = scores(df["target"], df["risk"], args.threshold)
    ci, n_ok = patient_bootstrap(df, args.threshold, args.n_boot)
    summary = {"threshold": args.threshold, "lesions": len(df), "patients": int(df["patient_id"].nunique()),
               "point": point, "patient_bootstrap_95ci": ci, "bootstrap_runs": n_ok}

    # ---- 2. is the result driven by a few patients? ----
    top = df[df["target"] == 1].groupby("patient_id").size().sort_values(ascending=False).head(3)
    loo = {}
    for pid, n in top.items():
        rest = df[df["patient_id"] != pid]
        s = scores(rest["target"], rest["risk"], args.threshold)
        loo[pid] = {"malignant_removed": int(n), "recall": s["recall"], "ROC-AUC": s["ROC-AUC"], "pAUC": s["pAUC"]}
    summary["leave_one_patient_out"] = loo

    # ---- 3. per hospital ----
    if "attribution" in df:
        rows = []
        for name, g in df.groupby("attribution"):
            s = scores(g["target"], g["risk"], args.threshold)
            rows.append({"hospital": name, "images": len(g), "malignant": s["malignant"], "recall": s["recall"],
                         "false_alarm_rate": s["false_alarm_rate"],
                         "ROC-AUC (>=3 cancers)": s["ROC-AUC"] if s["malignant"] >= 3 else np.nan})
        pd.DataFrame(rows).sort_values("images", ascending=False).to_csv(out / "per_hospital.csv", index=False)

    # ---- 4. every cancer: found or missed, and what it would cost to catch it ----
    benign_risk = np.sort(df.loc[df["target"] == 0, "risk"].to_numpy())
    cancers = df[df["target"] == 1].copy()
    cancers["found"] = cancers["risk"] >= args.threshold
    cancers["benign_scoring_higher"] = 1 - np.searchsorted(benign_risk, cancers["risk"], side="left") / len(benign_risk)
    cancers = cancers.sort_values("risk")
    cancers.to_csv(out / "cancers_test.csv", index=False)
    summary["missed_by_patient"] = (cancers[~cancers["found"]].groupby("patient_id").size()
                                    .sort_values(ascending=False).head(5).to_dict())
    summary["share_of_missed_still_in_top_20pct"] = float((cancers.loc[~cancers["found"], "benign_scoring_higher"] <= 0.20).mean())

    # ---- 5. missed vs found (exploratory) ----
    prof = []
    for col in ["clin_size_long_diam_mm", "age_approx", "tbp_lv_nevi_confidence", "ugly_duckling_score",
                "hue_patient_z", "contrast_patient_z", "patient_lesions", "patient_malignant"]:
        if col in cancers and cancers[col].notna().sum() > 3:
            a, b = cancers.loc[cancers["found"], col].dropna(), cancers.loc[~cancers["found"], col].dropna()
            p = stats.mannwhitneyu(a, b).pvalue if len(a) and len(b) else np.nan
            prof.append({"variable": col, "found median": a.median(), "missed median": b.median(), "Mann-Whitney p": p})
    for col in ["iddx_3", "anatom_site_general", "attribution", "sex"]:
        if col in cancers:
            t = cancers.groupby(col)["found"].agg(["size", "mean"]).rename(columns={"size": "cancers", "mean": "share found"})
            for level, r in t.iterrows():
                prof.append({"variable": f"{col} = {level}", "found median": r["share found"], "missed median": np.nan,
                             "Mann-Whitney p": np.nan, "cancers": int(r["cancers"])})
    pd.DataFrame(prof).to_csv(out / "missed_vs_found.csv", index=False)

    (out / "test_summary.json").write_text(json.dumps(summary, indent=2, default=float))
    print(json.dumps({k: summary[k] for k in ["point", "patient_bootstrap_95ci", "leave_one_patient_out",
                                              "missed_by_patient", "share_of_missed_still_in_top_20pct"]},
                     indent=2, default=float))
    print("saved to", out)


if __name__ == "__main__":
    main()
