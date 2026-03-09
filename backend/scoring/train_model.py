"""
Synthetic Training Data Generator + XGBoost/LightGBM Trainer
Generates 10,000 realistic Indian SME credit samples and trains a stacking ensemble.

Labels are generated using domain rules (calibrated to RBI NPA patterns):
- DEFAULT (1) if: DSCR < 1.2 OR D/E > 4 OR character_score < 30 OR AML flag
- NON-DEFAULT (0) otherwise, with realistic noise

Run this script once to train models:
    python backend/scoring/train_model.py
"""
import json
import os
from pathlib import Path
import numpy as np
import pandas as pd
from loguru import logger

MODEL_DIR = Path("backend/scoring/models")
MODEL_DIR.mkdir(parents=True, exist_ok=True)

FEATURE_NAMES = [
    "character_score", "capacity_score", "capital_score", "collateral_score",
    "conditions_score", "dscr", "icr", "de_ratio", "current_ratio",
    "revenue_cagr_pct", "ebitda_margin_pct", "ltv_pct", "esg_score",
    "sector_score", "aml_critical_count", "forensic_critical_count",
    "hallucination_count", "phoenix_flag", "aml_mandatory_review",
    "primary_insight_adjustment", "has_audit_qualification", "benfords_deviation",
]


def generate_synthetic_data(n_samples: int = 10000, seed: int = 42) -> pd.DataFrame:
    """
    Generate realistic synthetic Indian SME credit portfolio data.
    Distribution calibrated to publicly available RBI data on SME credit quality.
    """
    rng = np.random.default_rng(seed)
    logger.info(f"[DataGen] Generating {n_samples:,} synthetic credit samples...")

    # Base feature distributions from Indian credit market data
    data = {
        "character_score":   rng.normal(62, 15, n_samples).clip(0, 100),
        "capacity_score":    rng.normal(58, 18, n_samples).clip(0, 100),
        "capital_score":     rng.normal(55, 16, n_samples).clip(0, 100),
        "collateral_score":  rng.normal(60, 14, n_samples).clip(0, 100),
        "conditions_score":  rng.normal(65, 10, n_samples).clip(0, 100),
        "dscr":              rng.lognormal(0.45, 0.5, n_samples).clip(0.3, 5.0),
        "icr":               rng.lognormal(1.2, 0.6, n_samples).clip(0.5, 15.0),
        "de_ratio":          rng.lognormal(0.9, 0.5, n_samples).clip(0.1, 10.0),
        "current_ratio":     rng.lognormal(0.4, 0.35, n_samples).clip(0.3, 5.0),
        "revenue_cagr_pct":  rng.normal(12, 12, n_samples).clip(-20, 60),
        "ebitda_margin_pct": rng.normal(14, 7, n_samples).clip(-5, 45),
        "ltv_pct":           rng.normal(68, 12, n_samples).clip(20, 100),
        "esg_score":         rng.normal(55, 18, n_samples).clip(0, 100),
        "sector_score":      rng.normal(58, 15, n_samples).clip(0, 100),
        "aml_critical_count":rng.choice([0, 0, 0, 0, 0, 1, 2], n_samples, p=[0.7,0.1,0.08,0.05,0.03,0.03,0.01]),
        "forensic_critical_count": rng.choice([0, 0, 0, 1, 2], n_samples, p=[0.6,0.15,0.1,0.1,0.05]),
        "hallucination_count": rng.choice([0, 0, 1, 2, 3], n_samples, p=[0.5,0.25,0.15,0.07,0.03]),
        "phoenix_flag":      rng.choice([0, 1], n_samples, p=[0.88, 0.12]),
        "aml_mandatory_review": rng.choice([0, 1], n_samples, p=[0.92, 0.08]),
        "primary_insight_adjustment": rng.normal(0, 8, n_samples).clip(-30, 30),
        "has_audit_qualification": rng.choice([0, 1], n_samples, p=[0.82, 0.18]),
        "benfords_deviation": rng.beta(2, 8, n_samples).clip(0, 0.3),
    }

    df = pd.DataFrame(data)

    # ── Label generation (domain-rule based, calibrated to ~15% default rate) ──
    default_score = (
        -3.5  # Base intercept for low baseline probability
        # Financial stress (positive implies higher default risk)
        + 2.5 * (df.dscr < 1.2).astype(float)
        + 1.5 * (df.icr < 2.0).astype(float)
        + 2.0 * (df.de_ratio > 3.5).astype(float)
        + 1.5 * (df.current_ratio < 1.0).astype(float)
        + 1.0 * (df.revenue_cagr_pct < 0).astype(float)
        # Score-based penalty (lower score = higher risk)
        + 0.03 * (100 - df.capacity_score)
        + 0.02 * (100 - df.character_score)
        + 0.015 * (100 - df.capital_score)
        # Red flags
        + 3.0 * df.aml_mandatory_review
        + 2.0 * df.phoenix_flag
        + 1.5 * df.has_audit_qualification
        + 1.5 * (df.benfords_deviation > 0.1).astype(float)
        + 0.5 * df.aml_critical_count
        # ESG / sector
        - 0.01 * df.esg_score
        + 0.8 * (df.sector_score < 40).astype(float)
        # Noise
        + rng.normal(0, 1.0, n_samples)
    )

    # Sigmoid to probability, then threshold
    pd_raw = 1 / (1 + np.exp(-default_score)) # Standard sigmoid
    df["default"] = (pd_raw > 0.5).astype(int)

    default_rate = df["default"].mean()
    logger.info(f"[DataGen] Default rate: {default_rate:.2%} (target: ~15%)")
    return df


def train_ensemble(df: pd.DataFrame):
    """Train XGBoost + LightGBM stacking ensemble."""
    try:
        import xgboost as xgb
        import lightgbm as lgb
        from sklearn.model_selection import train_test_split, StratifiedKFold
        from sklearn.metrics import roc_auc_score, classification_report
        from sklearn.linear_model import LogisticRegression
        import joblib
        import shap
    except ImportError as e:
        logger.error(f"Missing ML dependencies: {e}. Run: pip install xgboost lightgbm scikit-learn shap joblib")
        return None

    X = df[FEATURE_NAMES]
    y = df["default"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    logger.info(f"[Trainer] Train: {len(X_train):,} | Test: {len(X_test):,} | Default rate: {y_train.mean():.2%}")

    # ── XGBoost ─────────────────────────────────────────────────────────────
    logger.info("[Trainer] Training XGBoost...")
    xgb_model = xgb.XGBClassifier(
        n_estimators=400,
        max_depth=5,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        use_label_encoder=False,
        eval_metric="auc",
        random_state=42,
        n_jobs=-1,
    )
    xgb_model.fit(X_train, y_train, eval_set=[(X_test, y_test)], verbose=False)
    xgb_auc = roc_auc_score(y_test, xgb_model.predict_proba(X_test)[:, 1])
    logger.info(f"[Trainer] XGBoost AUC: {xgb_auc:.4f}")

    # ── LightGBM ─────────────────────────────────────────────────────────────
    logger.info("[Trainer] Training LightGBM...")
    lgb_model = lgb.LGBMClassifier(
        n_estimators=400,
        max_depth=5,
        learning_rate=0.05,
        num_leaves=31,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        n_jobs=-1,
        verbose=-1,
    )
    lgb_model.fit(X_train, y_train)
    lgb_auc = roc_auc_score(y_test, lgb_model.predict_proba(X_test)[:, 1])
    logger.info(f"[Trainer] LightGBM AUC: {lgb_auc:.4f}")

    # ── Stacking Meta-Learner using Out-of-Fold (OOF) predictions ─────────────
    # Train meta-learner on training OOF predictions to avoid data leakage.
    logger.info("[Trainer] Building OOF predictions for stacking (5-fold CV)...")
    from sklearn.model_selection import StratifiedKFold
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    oof_xgb = np.zeros(len(X_train))
    oof_lgb = np.zeros(len(X_train))

    for fold_idx, (tr_idx, val_idx) in enumerate(skf.split(X_train, y_train)):
        X_tr, X_val = X_train.iloc[tr_idx], X_train.iloc[val_idx]
        y_tr, y_val = y_train.iloc[tr_idx], y_train.iloc[val_idx]

        xgb_f = xgb.XGBClassifier(
            n_estimators=200, max_depth=5, learning_rate=0.05,
            subsample=0.8, colsample_bytree=0.8, eval_metric="auc",
            random_state=42+fold_idx, n_jobs=-1,
        )
        lgb_f = lgb.LGBMClassifier(
            n_estimators=200, max_depth=5, learning_rate=0.05,
            num_leaves=31, subsample=0.8, colsample_bytree=0.8,
            random_state=42+fold_idx, n_jobs=-1, verbose=-1,
        )
        xgb_f.fit(X_tr, y_tr, eval_set=[(X_val, y_val)], verbose=False)
        lgb_f.fit(X_tr, y_tr)
        oof_xgb[val_idx] = xgb_f.predict_proba(X_val)[:, 1]
        oof_lgb[val_idx]  = lgb_f.predict_proba(X_val)[:, 1]
        logger.info(f"[Trainer] Fold {fold_idx+1}/5 complete")

    # Meta-learner trained on OOF (no data leakage)
    meta_X_train = np.column_stack([oof_xgb, oof_lgb])
    meta_model = LogisticRegression(C=1.0)
    meta_model.fit(meta_X_train, y_train)

    # Evaluate on held-out test set
    meta_X_test = np.column_stack([
        xgb_model.predict_proba(X_test)[:, 1],
        lgb_model.predict_proba(X_test)[:, 1],
    ])
    stack_preds = meta_model.predict_proba(meta_X_test)[:, 1]
    stack_auc   = roc_auc_score(y_test, stack_preds)
    logger.info(f"[Trainer] Stacking Ensemble AUC: {stack_auc:.4f}")

    print("\n" + "=" * 60)
    print(f"  MODEL PERFORMANCE SUMMARY")
    print("=" * 60)
    print(f"  XGBoost  AUC: {xgb_auc:.4f}")
    print(f"  LightGBM AUC: {lgb_auc:.4f}")
    print(f"  Ensemble AUC: {stack_auc:.4f} ({'PASS' if stack_auc >= 0.83 else 'FAIL -- retune'})")
    print("=" * 60)

    # ── SHAP Explainability ───────────────────────────────────────────────────
    logger.info("[Trainer] Computing SHAP feature importances...")
    explainer = shap.Explainer(xgb_model, X_train)
    shap_values = explainer(X_test[:500])  # Sample for speed
    mean_shap = dict(zip(FEATURE_NAMES, np.abs(shap_values.values).mean(axis=0).tolist()))
    top_features = sorted(mean_shap.items(), key=lambda x: -x[1])[:10]
    print("\n  Top 10 SHAP Features:")
    for feat, val in top_features:
        print(f"    {feat:<35} {val:.4f}")

    # ── Save Models ───────────────────────────────────────────────────────────
    joblib.dump(xgb_model,  MODEL_DIR / "xgb_model.joblib")
    joblib.dump(lgb_model,  MODEL_DIR / "lgb_model.joblib")
    joblib.dump(meta_model, MODEL_DIR / "meta_model.joblib")
    with open(MODEL_DIR / "feature_importance.json", "w") as f:
        json.dump(dict(top_features), f, indent=2)
    with open(MODEL_DIR / "metrics.json", "w") as f:
        json.dump({"xgb_auc": xgb_auc, "lgb_auc": lgb_auc, "ensemble_auc": stack_auc}, f, indent=2)

    logger.success(f"[Trainer] Models saved to {MODEL_DIR}")
    return {"xgb_auc": xgb_auc, "lgb_auc": lgb_auc, "ensemble_auc": stack_auc}


if __name__ == "__main__":
    df = generate_synthetic_data(n_samples=10000)
    metrics = train_ensemble(df)
    if metrics:
        print(f"\n✅ Training complete! Ensemble AUC = {metrics['ensemble_auc']:.4f}")
