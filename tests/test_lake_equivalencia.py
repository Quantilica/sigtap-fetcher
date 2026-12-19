"""Prova de equivalência: o arquivo do ano tem as mesmas linhas de cada competência.

``golden/lake_por_competencia.json`` é o retrato do mesmo bruto gravado, sem contrato,
com um Parquet por tabela e competência (colunas ``co_*``, ``vl_*``): dele só se usa
a contagem de linhas por tabela e competência. ``golden/tipado.json`` é o retrato do
conversor atual, com o contrato de colunas (nomes e tipos do lake): o conteúdo de cada
competência, separada pelo mês da coluna ``competencia``, tem de coincidir; só a pasta
muda.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

pytest.importorskip("quantilica.analytics.lake")

from sigtap_fetcher.lake import converter  # noqa: E402

from .lake_fixtures import (  # noqa: E402
    GOLDEN,
    GOLDEN_ANTIGO,
    build_raw,
    parquets,
    snapshot,
)

#: ``tb_subgrupo`` do retrato antigo é a ``tb_sub_grupo`` da fonte real
_RENOMEADAS = {"tb_subgrupo": "tb_sub_grupo"}


def _golden() -> dict:
    return json.loads(GOLDEN.read_text(encoding="utf-8"))["lake"]


def _golden_antigo() -> dict:
    antigo = json.loads(GOLDEN_ANTIGO.read_text(encoding="utf-8"))["lake"]
    return {_RENOMEADAS.get(t, t): dados for t, dados in antigo.items()}


def test_conteudo_de_cada_competencia_igual_ao_retrato_tipado(tmp_path: Path) -> None:
    build_raw(tmp_path / "raw")
    res = converter.convert(tmp_path / "raw", tmp_path / "lake")
    assert not res.errors

    atual = json.loads(json.dumps(snapshot(tmp_path / "lake"), ensure_ascii=False))
    golden = {t: dados["periodos"] for t, dados in _golden().items()}

    assert sorted(atual) == sorted(golden)
    for tabela, esperado in golden.items():
        assert atual[tabela] == esperado, tabela


def test_mesmas_linhas_por_competencia_que_o_conversor_sem_contrato(
    tmp_path: Path,
) -> None:
    """Tipar não perde nem duplica linha: a contagem por tabela e competência fica."""
    build_raw(tmp_path / "raw")
    converter.convert(tmp_path / "raw", tmp_path / "lake")

    atual = snapshot(tmp_path / "lake")
    antigo = _golden_antigo()

    assert sorted(atual) == sorted(antigo)
    for tabela, esperado in antigo.items():
        assert {c: d["linhas"] for c, d in atual[tabela].items()} == {
            c: d["linhas"] for c, d in esperado["periodos"].items()
        }, tabela


def test_um_parquet_por_tabela_e_ano(tmp_path: Path) -> None:
    build_raw(tmp_path / "raw")
    converter.convert(tmp_path / "raw", tmp_path / "lake")

    lake = tmp_path / "lake" / "sigtap"
    esperado = {
        f"{tabela}/ano={comp[:4]}/{tabela}.parquet"
        for tabela, dados in _golden().items()
        for comp in dados["periodos"]
    }
    obtido = {str(p.relative_to(lake)) for p in parquets(tmp_path / "lake")}
    assert obtido == esperado
    # 5 tabelas em 3 anos (2008, 2016 e 2026, que junta 3 competências): 15 arquivos.
    assert len(obtido) == 15
    assert not list(lake.rglob("mes=*"))


def test_ano_e_mes_vem_da_particao_e_da_competencia(tmp_path: Path) -> None:
    """A partição é só ``ano``; o mês está em ``competencia`` (data do primeiro dia do
    mês), que concorda com a partição: o Parquet não tem coluna ``mes``."""
    import polars as pl
    from quantilica.analytics.lake import scan_dataset

    build_raw(tmp_path / "raw")
    converter.convert(tmp_path / "raw", tmp_path / "lake")
    df = scan_dataset(tmp_path / "lake" / "sigtap" / "tb_grupo").collect()

    assert {"competencia", "ano"} <= set(df.columns) and "mes" not in df.columns
    assert df.schema["competencia"] == pl.Date
    assert (df["competencia"].dt.year() == df["ano"]).all()
    assert (df["competencia"].dt.day() == 1).all()
    meses = df["competencia"].dt.strftime("%m")
    assert sorted(meses.unique().to_list()) == ["01", "05", "10", "11", "12"]
    assert df.filter(df["competencia"].dt.month() == 12).height == 1


def test_lake_profile_sai_mensal_sem_a_coluna_de_membro_mes(tmp_path: Path) -> None:
    """Ida e volta: o grupo do ano, com ``competencia`` (``date``) como dado e sem
    coluna ``mes``, volta ao perfil mensal pelo ``period`` de cada membro no rodapé."""
    pytest.importorskip("pyarrow")
    from quantilica.core.lake_profile import profile_from_lake

    build_raw(tmp_path / "raw")
    converter.convert(tmp_path / "raw", tmp_path / "lake")

    perfil = profile_from_lake(tmp_path / "lake", "sigtap", "tb_grupo")

    doc = perfil.perfil
    assert doc["granularidade"] == "mensal"
    assert doc["periodos"] == ["2008-01", "2016-05", "2026-10", "2026-11", "2026-12"]
    assert doc["linhas"] == [2, 2, 2, 8, 1]
    assert {"competencia", "versao"} <= set(doc["colunas"])
    assert "mes" not in doc["colunas"]
    # Os nulos também são mensais: ``data_competencia`` vem vazia em 4 das 8 linhas de
    # 2026-11 e na linha única de 2026-12.
    assert doc["colunas"]["data_competencia"]["nulos"] == [0, 0, 0, 4, 1]
    assert doc["colunas"]["nome_grupo"]["nulos"] == [0, 0, 0, 0, 0]
