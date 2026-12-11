"""Valor agregado de Nu por el método del ingreso: remuneración + utilidad antes de impuestos + depreciación.

Es una aproximación: deja por fuera impuestos indirectos netos y no separa lo producido en cada país.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
NECESARIOS = ["remuneracion", "utilidad_antes_impuestos", "depreciacion_amortizacion"]


def valor_agregado(t: pd.DataFrame) -> pd.DataFrame:
    a = t.pivot_table(index="anio", columns="rubro", values="valor", aggfunc="sum")
    a = a.dropna(subset=[c for c in NECESARIOS if c in a.columns])
    if any(c not in a.columns for c in NECESARIOS):
        raise ValueError(f"faltan rubros: {[c for c in NECESARIOS if c not in a.columns]}")
    a["valor_agregado"] = a[NECESARIOS].sum(axis=1)
    return a.reset_index()


def main() -> None:
    t = pd.read_csv(RAIZ / "datos" / "nu_anual.csv")
    va = valor_agregado(t)
    salida = RAIZ / "resultados" / "valor_agregado.json"
    salida.parent.mkdir(exist_ok=True)
    salida.write_text(json.dumps({"unidad": "dólares corrientes", "filas": va.to_dict(orient="records")}, indent=2) + "\n")
    print(va.to_string(index=False))


if __name__ == "__main__":
    main()
