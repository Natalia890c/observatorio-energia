import pandas as pd

from dashboard import datos


def test_cargar_horario_agrega_dia_de_semana_para_dashboard(tmp_path, monkeypatch):
    pd.DataFrame({
        "fecha": ["2025-01-01"],
        "hora": [0],
        "demanda_mwh": [1234.0],
    }).to_parquet(tmp_path / "fact_mercado_horario.parquet", index=False)
    monkeypatch.setattr(datos, "CARPETA_ORO", tmp_path)

    horario = datos.cargar("fact_mercado_horario")

    assert horario.loc[0, "dia_semana"] == 2
    assert horario.loc[0, "dia_nombre"] == "Miércoles"


def test_demanda_por_agrupa_demanda_mwh():
    horario = pd.DataFrame({
        "hora": [0, 0, 1],
        "demanda_mwh": [1000.0, 1500.0, 2000.0],
    })

    resultado = datos.demanda_por(horario, "hora")

    assert resultado.to_dict("records") == [
        {"hora": 0, "demanda_mwh": 1250.0},
        {"hora": 1, "demanda_mwh": 2000.0},
    ]
