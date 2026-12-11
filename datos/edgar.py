"""Baja los datos XBRL de Nu Holdings desde SEC EDGAR y deja una tabla anual con los rubros del valor agregado.

Corre en GitHub Actions. Salida: datos/nu_anual.csv (año fiscal, rubro, valor en miles de dólares, concepto usado).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pandas as pd
import requests

RAIZ = Path(__file__).resolve().parent
CIK = "0001691493"
URL = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{CIK}.json"
# La SEC pide un User-Agent con nombre y un correo de contacto real, y rechaza con 403 los demás (incluido el
# noreply de GitHub). El correo no va en el código: sale del secreto SEC_CONTACTO del repositorio.
def cabeceras() -> dict:
    contacto = os.environ.get("SEC_CONTACTO", "").strip()
    if "@" not in contacto:
        sys.exit("Falta el secreto SEC_CONTACTO (un correo de contacto) para identificarse ante la SEC.")
    return {"User-Agent": f"Jose Nicolas Forero {contacto}", "Accept-Encoding": "gzip, deflate", "Host": "data.sec.gov"}

# Nu reporta en NIIF (taxonomía ifrs-full). Para cada rubro, los conceptos en orden de preferencia.
RUBROS = {
    "remuneracion": ["EmployeeBenefitsExpense", "PersonnelExpenses"],
    "utilidad_antes_impuestos": ["ProfitLossBeforeTax"],
    "depreciacion_amortizacion": ["DepreciationAndAmortisationExpense", "DepreciationAmortisationAndImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss"],
}


def anuales(hechos: dict, concepto: str) -> pd.DataFrame:
    """Valores anuales (formularios 20-F, periodos de unos 12 meses) de un concepto, el último reportado por año."""
    nodo = hechos.get("facts", {}).get("ifrs-full", {}).get(concepto)
    if not nodo:
        return pd.DataFrame(columns=["anio", "valor"])
    filas = []
    for unidad, valores in nodo.get("units", {}).items():
        if unidad != "USD":
            continue
        for v in valores:
            if not v.get("form", "").startswith("20-F") or "start" not in v:
                continue
            dias = (pd.Timestamp(v["end"]) - pd.Timestamp(v["start"])).days
            if 350 <= dias <= 380:
                filas.append({"anio": pd.Timestamp(v["end"]).year, "valor": v["val"], "presentado": v.get("filed", "")})
    if not filas:
        return pd.DataFrame(columns=["anio", "valor"])
    d = pd.DataFrame(filas).sort_values(["anio", "presentado"])
    return d.groupby("anio", as_index=False).last()[["anio", "valor"]]


def tabla(hechos: dict) -> pd.DataFrame:
    partes = []
    for rubro, conceptos in RUBROS.items():
        for c in conceptos:
            d = anuales(hechos, c)
            if not d.empty:
                partes.append(d.assign(rubro=rubro, concepto=c))
                break
    if not partes:
        return pd.DataFrame(columns=["anio", "rubro", "valor", "concepto"])
    return pd.concat(partes)[["anio", "rubro", "valor", "concepto"]].sort_values(["rubro", "anio"])


def main() -> None:
    r = requests.get(URL, headers=cabeceras(), timeout=60)
    if r.status_code != 200:
        sys.exit(f"SEC respondió {r.status_code}: {r.text[:300]}")
    hechos = r.json()
    t = tabla(hechos)
    faltan = set(RUBROS) - set(t["rubro"])
    disponibles = sorted(hechos.get("facts", {}).get("ifrs-full", {}))
    (RAIZ / "conceptos_disponibles.json").write_text(json.dumps(disponibles, indent=1) + "\n")
    t.to_csv(RAIZ / "nu_anual.csv", index=False)
    print(t.to_string(index=False))
    if faltan:
        sys.exit(f"Faltan rubros {sorted(faltan)}; revisar datos/conceptos_disponibles.json")


if __name__ == "__main__":
    main()
