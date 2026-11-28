from pathlib import Path
from datetime import date

import duckdb


RAIZ = Path(__file__).resolve().parents[1]


def test_consulta_oro_devuelve_meses_y_promedios_esperados():
    con = duckdb.connect()
    con.execute("""
        CREATE TABLE fact_mercado_horario (
            fecha DATE,
            precio_bolsa DOUBLE,
            demanda_mwh DOUBLE
        )
    """)
    con.executemany(
        "INSERT INTO fact_mercado_horario VALUES (?, ?, ?)",
        [
            ("2025-01-01", 100, 10),
            ("2025-01-02", 200, 30),
            ("2025-02-01", 300, 50),
        ],
    )
    consulta = (RAIZ / "consultas" / "oro" / "01_precio_demanda_mensual.sql")
    try:
        filas = con.execute(consulta.read_text(encoding="utf-8")).fetchall()
    finally:
        con.close()

    assert filas == [
        (date(2025, 1, 1), 150.0, 20.0, 2),
        (date(2025, 2, 1), 300.0, 50.0, 1),
    ]


def test_consulta_oro_agrega_ventas_por_municipio_y_segmento():
    con = duckdb.connect()
    con.execute("""
        CREATE TABLE fact_ventas_mensual (
            municipio_id INTEGER,
            segmento_id INTEGER,
            tipo_compra VARCHAR,
            energia_kwh DOUBLE,
            valor_cop DOUBLE,
            clientes INTEGER
        )
    """)
    con.executemany(
        "INSERT INTO fact_ventas_mensual VALUES (?, ?, ?, ?, ?, ?)",
        [
            (1, 10, "Contrato", 100.0, 900.0, 2),
            (1, 10, "Contrato", 200.0, 1800.0, 3),
            (2, 20, "Bolsa", 50.0, 600.0, 1),
        ],
    )
    consulta = (RAIZ / "consultas" / "oro" / "03_ventas_municipio_segmento.sql")
    try:
        filas = con.execute(consulta.read_text(encoding="utf-8")).fetchall()
    finally:
        con.close()

    assert filas == [
        (1, 10, "Contrato", 300.0, 2700.0, 5),
        (2, 20, "Bolsa", 50.0, 600.0, 1),
    ]
