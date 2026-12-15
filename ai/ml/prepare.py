"""Pipeline de preparación de datos del módulo de IA BetGO.

Metodología del proyecto académico de IA (sin usar su dataset clínico):
- exclusión de identificadores
- deduplicación
- imputación (mediana numéricas / moda categóricas)
- reglas de validación deportivas
- codificación binaria/ordinal/one-hot
- comparación MinMax vs StandardScaler (se adopta StandardScaler)
- split estratificado 80/20 con random_state fijo
- exportación CSV + relectura de control
"""

from __future__ import annotations

import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder, StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from config import (  # noqa: E402
    DATASET_PARTIDOS,
    DATA_DIR,
    FEATURE_COLUMNS,
    FEATURE_RANGES,
    LIGAS,
    NUMERIC_FEATURES,
    RESULTADOS,
)

RANDOM_STATE = 42
TEST_SIZE = 0.2

# Categórica de referencia para one-hot (regresión logística interpretable)
LIGA_REFERENCE = LIGAS[0]


def load_partidos(path: Path | None = None) -> pd.DataFrame:
    path = path or DATASET_PARTIDOS
    if not Path(path).is_file():
        raise FileNotFoundError(
            f"No existe {path}. Ejecuta antes: python -m ml.dataset"
        )
    return pd.read_csv(path)


def dedupe(df: pd.DataFrame) -> pd.DataFrame:
    before = len(df)
    if "id_partido" in df.columns:
        out = df.drop_duplicates(subset=["id_partido"], keep="first")
    else:
        out = df.drop_duplicates(keep="first")
    dropped = before - len(out)
    if dropped:
        print(f"  dedupe: eliminados {dropped} duplicados")
    return out.reset_index(drop=True)


def apply_domain_rules(df: pd.DataFrame) -> pd.DataFrame:
    """Corrige valores inconsistentes con la mediana de válidos / recorta rangos."""
    out = df.copy()
    for col, (lo, hi) in FEATURE_RANGES.items():
        if col not in out.columns:
            continue
        s = pd.to_numeric(out[col], errors="coerce")
        valid = s[(s >= lo) & (s <= hi)]
        med = float(valid.median()) if len(valid) else float((lo + hi) / 2)
        mask_bad = s.isna() | (s < lo) | (s > hi)
        if mask_bad.any():
            if col == "dias_descanso":
                # regla: recorte al rango
                out.loc[mask_bad, col] = s[mask_bad].clip(lo, hi)
            else:
                out.loc[mask_bad, col] = med
        out[col] = out[col].astype(float)
    # resultado ∈ 3 clases
    if "resultado" in out.columns:
        out = out[out["resultado"].isin(RESULTADOS)].reset_index(drop=True)
    # cuotas si estuvieran presentes
    for c in ("cuota_local", "cuota_empate", "cuota_visitante"):
        if c in out.columns:
            out = out[out[c].isna() | (out[c] >= 1.01)].reset_index(drop=True)
    return out


def impute(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in NUMERIC_FEATURES:
        if col in out.columns:
            med = out[col].median()
            out[col] = out[col].fillna(med)
    if "liga" in out.columns:
        mode = out["liga"].mode(dropna=True)
        fill = mode.iloc[0] if len(mode) else LIGA_REFERENCE
        out["liga"] = out["liga"].fillna(fill)
    return out


def build_preprocessor(scale: str = "standard") -> ColumnTransformer:
    """ColumnTransformer serializable junto al modelo.

    OneHotEncoder con drop='first' conserva una categoría de referencia
    para la regresión logística.
    """
    if scale == "minmax":
        scaler = MinMaxScaler()
    else:
        scaler = StandardScaler()
    numeric = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median")),
            ("scaler", scaler),
        ]
    )
    categorical = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            (
                "onehot",
                OneHotEncoder(drop="first", handle_unknown="ignore", sparse_output=False),
            ),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("num", numeric, NUMERIC_FEATURES),
            ("cat", categorical, ["liga"]),
        ]
    )


def compare_scalers(df: pd.DataFrame) -> dict:
    """Compara MinMax vs StandardScaler (documentación + verificación de dominio)."""
    X = df[NUMERIC_FEATURES].to_numpy(dtype=float)
    mm = MinMaxScaler().fit(X)
    ss = StandardScaler().fit(X)
    mm_t = mm.transform(X)
    ss_t = ss.transform(X)
    report = {
        "minmax": {
            "min": float(np.min(mm_t)),
            "max": float(np.max(mm_t)),
            "media": float(np.mean(mm_t)),
            "std": float(np.std(mm_t)),
        },
        "standard": {
            "min": float(np.min(ss_t)),
            "max": float(np.max(ss_t)),
            "media": float(np.mean(ss_t)),
            "std": float(np.std(ss_t)),
        },
        "adoptado": "standard",
        "motivo": (
            "StandardScaler es más robusto frente a valores extremos y deja media 0 / "
            "desviación 1, adecuado para regresión logística y árboles; el escalador se "
            "ajusta solo sobre train (pipeline serializable)."
        ),
    }
    return report


def prepare(
    df: pd.DataFrame | None = None,
    export_path: Path | None = None,
) -> dict:
    """Pipeline completo de preparación. Devuelve dict con splits y metadatos."""
    if df is None:
        df = load_partidos()
    n0 = len(df)
    df = dedupe(df)
    df = apply_domain_rules(df)
    df = impute(df)

    # Separación X / y
    y = df["resultado"].astype(str)
    X = df[FEATURE_COLUMNS].copy()

    # Codificación one-hot documentada (además del ColumnTransformer del pipeline)
    X_encoded = pd.get_dummies(X, columns=["liga"], prefix="liga", drop_first=True)

    # Split estratificado
    X_train, X_test, y_train, y_test = train_test_split(
        X_encoded,
        y,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=y,
    )
    scaler_report = compare_scalers(df)

    # Exportación preparada + relectura
    if export_path is None:
        export_path = DATA_DIR / "dataset_partidos_preparado.csv"
    export_path = Path(export_path)
    export_path.parent.mkdir(parents=True, exist_ok=True)
    prepared = X_encoded.copy()
    prepared["resultado"] = y.values
    prepared.to_csv(export_path, index=False)
    back = pd.read_csv(export_path)
    if len(back) != len(prepared) or back.isna().any().any():
        raise RuntimeError(f"relectura de control fallida en {export_path}")
    if list(back.columns) != list(prepared.columns):
        raise RuntimeError("columnas alteradas tras relectura")

    return {
        "X_train": X_train,
        "X_test": X_test,
        "y_train": y_train,
        "y_test": y_test,
        "X_full_encoded": X_encoded,
        "y_full": y,
        "scaler_comparison": scaler_report,
        "n_original": n0,
        "n_final": len(df),
        "export_path": export_path,
        "class_distribution": y.value_counts(normalize=True).to_dict(),
    }


def build_model_pipeline(estimator, scale: str = "standard") -> Pipeline:
    """Pipeline sklearn completo: preprocesamiento + clasificador."""
    return Pipeline(
        steps=[
            ("pre", build_preprocessor(scale=scale)),
            ("clf", estimator),
        ]
    )


if __name__ == "__main__":
    result = prepare()
    print(f"Preparación OK — {result['n_original']} → {result['n_final']} filas")
    print(f"Exportado: {result['export_path']}")
    print(f"Distribución de clases: {result['class_distribution']}")
    print(f"Comparación scalers: {result['scaler_comparison']['adoptado']}")
