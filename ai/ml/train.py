"""Entrenamiento real de modelos del módulo de IA BetGO.

Uso: python -m ml.train
Exporta:
  - ml/models/modelo_resultados.joblib (pipeline completo)
  - ml/models/metadatos.json
  - ml/models/reporte_evaluacion.json
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    log_loss,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import (  # noqa: E402
    DATASET_PARTIDOS,
    DATASET_SEED,
    EVAL_REPORT_PATH,
    FEATURE_COLUMNS,
    METADATA_PATH,
    MODEL_PATH,
    MODEL_VERSION,
    MODELS_DIR,
    RESULTADOS,
)
from ml.prepare import build_model_pipeline, load_partidos, prepare  # noqa: E402


def _file_hash(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _safe_ohe_auc(pipeline: Pipeline, X, y) -> float | None:
    try:
        proba = pipeline.predict_proba(X)
        classes = list(pipeline.named_steps["clf"].classes_)
        y_bin = np.zeros_like(proba, dtype=int)
        for i, c in enumerate(classes):
            y_bin[:, i] = (np.asarray(y) == c).astype(int)
        return float(roc_auc_score(y_bin, proba, average="macro", multi_class="ovr"))
    except Exception:
        return None


def evaluate_model(pipeline: Pipeline, X, y) -> dict:
    y_pred = pipeline.predict(X)
    proba = pipeline.predict_proba(X)
    classes = list(pipeline.named_steps["clf"].classes_)
    metrics = {
        "accuracy": float(accuracy_score(y, y_pred)),
        "precision_macro": float(
            precision_score(y, y_pred, average="macro", zero_division=0)
        ),
        "recall_macro": float(recall_score(y, y_pred, average="macro", zero_division=0)),
        "f1_macro": float(f1_score(y, y_pred, average="macro", zero_division=0)),
        "log_loss": float(log_loss(y, proba, labels=classes)),
        "roc_auc_ovr_macro": _safe_ohe_auc(pipeline, X, y),
        "classes": classes,
    }
    cm = confusion_matrix(y, y_pred, labels=RESULTADOS if set(classes) >= set(RESULTADOS) else classes)
    metrics["matriz_confusion"] = {
        "labels": RESULTADOS if set(classes) >= set(RESULTADOS) else classes,
        "values": cm.tolist(),
    }
    return metrics


def metrics_by_league(df: pd.DataFrame, pipeline: Pipeline, y_true_col: str = "resultado") -> dict:
    if "liga" not in df.columns:
        return {}
    out = {}
    for liga, group in df.groupby("liga"):
        y_true = group[y_true_col]
        y_pred = pipeline.predict(group[FEATURE_COLUMNS])
        out[str(liga)] = {
            "n": int(len(group)),
            "accuracy": float(accuracy_score(y_true, y_pred)),
            "f1_macro": float(f1_score(y_true, y_pred, average="macro", zero_division=0)),
        }
    return out


def calibration_bins(pipeline: Pipeline, X, y, n_bins: int = 10) -> list[dict]:
    proba = pipeline.predict_proba(X)
    classes = list(pipeline.named_steps["clf"].classes_)
    bins = []
    # Para cada clase, confianza media vs precisión (top-label calibration simplificada)
    conf = proba.max(axis=1)
    pred = np.array(classes)[np.argmax(proba, axis=1)]
    correct = (pred == np.asarray(y)).astype(float)
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    for i in range(n_bins):
        lo, hi = edges[i], edges[i + 1]
        mask = (conf >= lo) & (conf < hi if i < n_bins - 1 else conf <= hi)
        if not mask.any():
            bins.append(
                {
                    "bin": i,
                    "confianza_min": float(lo),
                    "confianza_max": float(hi),
                    "n": 0,
                    "confianza_media": None,
                    "precision": None,
                }
            )
            continue
        bins.append(
            {
                "bin": i,
                "confianza_min": float(lo),
                "confianza_max": float(hi),
                "n": int(mask.sum()),
                "confianza_media": float(conf[mask].mean()),
                "precision": float(correct[mask].mean()),
            }
        )
    return bins


def train(
    data_path: Path | None = None,
    n_estimators: int = 250,
    seed: int = DATASET_SEED,
    max_train_rows: int | None = None,
) -> dict:
    """Entrena los 3 modelos candidatos y exporta el seleccionado."""
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    source = Path(data_path) if data_path else DATASET_PARTIDOS
    df_raw = load_partidos(source)
    if max_train_rows is not None and len(df_raw) > max_train_rows:
        df_raw = df_raw.sample(n=max_train_rows, random_state=seed).reset_index(drop=True)

    # Preparación sobre el DataFrame crudo (dedupe + reglas + imputación)
    from ml.prepare import apply_domain_rules, dedupe, impute

    df_model = impute(apply_domain_rules(dedupe(df_raw.copy())))
    df_model = df_model.reset_index(drop=True)
    y_all = df_model["resultado"].astype(str)
    X_all = df_model[FEATURE_COLUMNS]

    # Split estratificado 80/20 (mismo random_state que ml.prepare)
    from sklearn.model_selection import train_test_split

    X_train_df, X_test_df, y_train_s, y_test_s = train_test_split(
        X_all,
        y_all,
        test_size=0.2,
        random_state=42,
        stratify=y_all,
    )

    candidates = {
        "logistic_regression": LogisticRegression(
            max_iter=2000,
            solver="lbfgs",
            random_state=seed,
        ),
        "decision_tree": DecisionTreeClassifier(random_state=seed),
        "random_forest": RandomForestClassifier(
            n_estimators=n_estimators,
            random_state=seed,
            n_jobs=-1,
        ),
    }

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=seed)
    per_model: dict[str, dict] = {}
    fitted: dict[str, Pipeline] = {}

    for name, est in candidates.items():
        pipe = build_model_pipeline(est)
        f1_scores = cross_val_score(pipe, X_train_df, y_train_s, cv=cv, scoring="f1_macro")
        # log-loss: usamos scoring negativo y convertimos
        ll_scores = cross_val_score(
            pipe, X_train_df, y_train_s, cv=cv, scoring="neg_log_loss"
        )
        pipe.fit(X_train_df, y_train_s)
        fitted[name] = pipe
        test_m = evaluate_model(pipe, X_test_df, y_test_s)
        per_model[name] = {
            "cv_f1_macro_mean": float(np.mean(f1_scores)),
            "cv_f1_macro_std": float(np.std(f1_scores)),
            "cv_log_loss_mean": float(-np.mean(ll_scores)),
            "cv_log_loss_std": float(np.std(ll_scores)),
            "test": test_m,
        }
        print(
            f"[{name}] CV F1={per_model[name]['cv_f1_macro_mean']:.4f}±{per_model[name]['cv_f1_macro_std']:.4f} "
            f"logloss={per_model[name]['cv_log_loss_mean']:.4f} | "
            f"test acc={test_m['accuracy']:.4f} f1={test_m['f1_macro']:.4f} "
            f"auc={test_m['roc_auc_ovr_macro']}"
        )

    # Selección: F1-macro (desempate log-loss menor)
    winner = sorted(
        per_model.items(),
        key=lambda kv: (-kv[1]["cv_f1_macro_mean"], kv[1]["cv_log_loss_mean"]),
    )[0][0]
    print(f"Modelo seleccionado: {winner}")

    # Reentrena el seleccionado con train completo (ya entrenado con X_train_df)
    best_pipe = fitted[winner]

    # Evaluación final en test
    final_test = evaluate_model(best_pipe, X_test_df, y_test_s)
    # Métricas por liga (usamos X_all recuperando liga del df limpio alineado)
    df_test_meta = df_model.loc[X_test_df.index]
    try:
        by_league = metrics_by_league(df_test_meta, best_pipe)
    except Exception as exc:
        by_league = {"error": str(exc)}
    calib = calibration_bins(best_pipe, X_test_df, y_test_s)

    dataset_hash = _file_hash(source) if source.is_file() else ""
    class_dist = y_all.value_counts(normalize=True).to_dict()
    class_counts = y_all.value_counts().to_dict()

    # Probabilidades modelo en dataset_cuotas si existe (opcional, educativo)
    try:
        from config import DATASET_CUOTAS

        cuotas_path = DATASET_CUOTAS
        if cuotas_path.is_file():
            cu = pd.read_csv(cuotas_path)
            part = pd.read_csv(source)
            merged = cu.merge(
                part[["id_partido"] + FEATURE_COLUMNS + ["resultado"]],
                on="id_partido",
                how="inner",
            )
            if len(merged):
                proba = best_pipe.predict_proba(merged[FEATURE_COLUMNS])
                classes = list(best_pipe.named_steps["clf"].classes_)
                colmap = {c: f"prob_modelo_{c}" for c in classes}
                for c in classes:
                    if colmap[c] in cu.columns:
                        idx = merged.index
                        cu.loc[idx, colmap[c]] = np.round(
                            proba[:, classes.index(c)], 4
                        )
                # EV educativo con stake de referencia 100 BG
                stake_ref = 100.0
                evs = []
                for _, r in merged.iterrows():
                    chosen = r["resultado"]
                    if chosen == "local":
                        p = float(proba[merged.index.get_loc(r.name), classes.index("local")]) if "local" in classes else 0.0
                        c = r["cuota_local"]
                    elif chosen == "empate":
                        p = float(proba[merged.index.get_loc(r.name), classes.index("empate")]) if "empate" in classes else 0.0
                        c = r["cuota_empate"]
                    else:
                        p = float(proba[merged.index.get_loc(r.name), classes.index("visitante")]) if "visitante" in classes else 0.0
                        c = r["cuota_visitante"]
                    ev = p * (c - 1.0) * stake_ref - (1.0 - p) * stake_ref
                    evs.append(round(ev, 3))
                # Alinea EV solo en filas merged
                for pos, (_, r) in enumerate(merged.iterrows()):
                    cu.loc[cu["id_partido"] == r["id_partido"], "valor_esperado_bg"] = evs[pos]
                cu.to_csv(cuotas_path, index=False)
                print(f"  dataset_cuotas actualizado con prob_modelo_* y valor_esperado_bg")
    except Exception as exc:
        print(f"  (aviso) no se pudo actualizar dataset_cuotas: {exc}")

    metadata = {
        "model_version": MODEL_VERSION,
        "fecha_entrenamiento": datetime.now(timezone.utc).isoformat(),
        "features": FEATURE_COLUMNS,
        "target": "resultado",
        "clases": RESULTADOS,
        "distribucion_clases": {str(k): float(v) for k, v in class_dist.items()},
        "conteo_clases": {str(k): int(v) for k, v in class_counts.items()},
        "dataset": {
            "path": str(source),
            "hash_sha256": dataset_hash,
            "n_filas": int(len(df_raw)),
            "seed": seed,
        },
        "algoritmos_candidatos": list(candidates.keys()),
        "seleccion": {
            "criterio": "F1-macro CV (desempate por menor log-loss CV)",
            "ganador": winner,
        },
        "metricas_por_modelo": per_model,
        "metricas_seleccionado": {
            "cv_f1_macro_mean": per_model[winner]["cv_f1_macro_mean"],
            "cv_log_loss_mean": per_model[winner]["cv_log_loss_mean"],
            "test": final_test,
        },
    }

    report = {
        "model_version": MODEL_VERSION,
        "modelo": winner,
        "matriz_confusion": final_test.get("matriz_confusion"),
        "metricas_test": final_test,
        "metricas_por_liga": by_league,
        "calibracion_reliability": calib,
        "comparacion_modelos": {
            k: {
                "cv_f1_macro_mean": v["cv_f1_macro_mean"],
                "cv_log_loss_mean": v["cv_log_loss_mean"],
                "test_accuracy": v["test"]["accuracy"],
                "test_f1_macro": v["test"]["f1_macro"],
                "test_roc_auc_ovr_macro": v["test"]["roc_auc_ovr_macro"],
            }
            for k, v in per_model.items()
        },
    }

    joblib.dump(best_pipe, MODEL_PATH)
    METADATA_PATH.write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
    EVAL_REPORT_PATH.write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    print("\n=== RESUMEN ENTRENAMIENTO ===")
    print(f"Dataset: {source.name} ({len(df_raw)} filas, hash {dataset_hash[:12]}…)")
    for name, m in per_model.items():
        t = m["test"]
        print(
            f"  {name:22s} CV-F1={m['cv_f1_macro_mean']:.4f}  "
            f"test_acc={t['accuracy']:.4f}  test_f1={t['f1_macro']:.4f}  "
            f"test_auc={t['roc_auc_ovr_macro']}  logloss={t['log_loss']:.4f}"
        )
    print(f"Ganador: {winner}")
    print(f"Exportado: {MODEL_PATH}")
    print(f"Metadatos: {METADATA_PATH}")
    print(f"Reporte:   {EVAL_REPORT_PATH}")
    return {
        "winner": winner,
        "per_model": per_model,
        "metadata": metadata,
        "report": report,
        "model_path": MODEL_PATH,
    }


def main() -> None:
    train()


if __name__ == "__main__":
    main()
