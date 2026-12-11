import pandas as pd
import pytest

from analisis.valor_agregado import valor_agregado
from datos.edgar import anuales, tabla


def _hecho(val, start, end, form="20-F", filed="2024-04-01"):
    return {"val": val, "start": start, "end": end, "form": form, "filed": filed}


HECHOS = {"facts": {"ifrs-full": {
    "EmployeeBenefitsExpense": {"units": {"USD": [
        _hecho(100, "2023-01-01", "2023-12-31"),
        _hecho(110, "2023-01-01", "2023-12-31", filed="2025-04-01"),   # reexpresado: gana el último
        _hecho(30, "2023-10-01", "2023-12-31"),                        # trimestre: se descarta
        _hecho(999, "2023-01-01", "2023-12-31", form="6-K"),           # no es 20-F: se descarta
    ]}},
    "ProfitLossBeforeTax": {"units": {"USD": [_hecho(50, "2023-01-01", "2023-12-31")]}},
    "DepreciationAndAmortisationExpense": {"units": {"USD": [_hecho(5, "2023-01-01", "2023-12-31")]}},
}}}


def test_anuales_filtra_periodo_formulario_y_toma_la_ultima_version():
    d = anuales(HECHOS, "EmployeeBenefitsExpense")
    assert d.to_dict(orient="records") == [{"anio": 2023, "valor": 110}]


def test_valor_agregado_suma_los_tres_rubros():
    va = valor_agregado(tabla(HECHOS))
    assert va.loc[0, "valor_agregado"] == pytest.approx(165)


def test_falta_un_rubro_avisa():
    t = pd.DataFrame({"anio": [2023], "rubro": ["remuneracion"], "valor": [1.0], "concepto": ["x"]})
    with pytest.raises(ValueError):
        valor_agregado(t)
