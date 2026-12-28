"""Testes do Parquet tipado do lake do SIGTAP (contratos de colunas empacotados)."""

from __future__ import annotations

import datetime as dt
import json
import zipfile
from decimal import Decimal
from importlib import resources
from pathlib import Path

import pytest

pytest.importorskip("quantilica.analytics.lake")
pytest.importorskip("duckdb")

import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402
from quantilica.analytics.lake import check_dataset  # noqa: E402
from quantilica.analytics.lake_nomes import (  # noqa: E402
    nome_conforma,
    tipo_logico_de_arrow,
    tipos_logicos_esperados,
)
from quantilica.analytics.schema import DataContract  # noqa: E402

from sigtap_fetcher.constants import ALL_TABLES  # noqa: E402
from sigtap_fetcher.lake import _com_ponto, contrato, converter  # noqa: E402

# --- contratos empacotados -----------------------------------------------------------


def test_cada_tabela_tem_contrato_empacotado_e_nenhum_e_orfao() -> None:
    pasta = resources.files("sigtap_fetcher") / "contratos"
    nomes = {
        item.name.removesuffix(".columns.toml")
        for item in pasta.iterdir()
        if item.name.endswith(".columns.toml")
    }
    assert nomes == set(ALL_TABLES) == set(converter.datasets())
    assert len(nomes) == 40


def test_contrato_ausente_e_erro() -> None:
    with pytest.raises(FileNotFoundError, match="nao-existe"):
        contrato("nao-existe")


@pytest.mark.parametrize("tabela", ALL_TABLES)
def test_contrato_da_tabela(tabela: str) -> None:
    c = contrato(tabela)

    assert isinstance(c, DataContract) and contrato(tabela) is c  # em cache
    versao = 3 if tabela == "rl_procedimento_cid" else 2  # o cid trocou um nome
    assert (c.dataset_id, c.version, c.conformado) == (tabela, versao, True)
    assert c.colunas_extras == "erro" and c.max_invalid_frac == 0.0
    c.check_definition()
    assert DataContract.from_toml(c.to_toml()).sha256() == c.sha256()
    nomes = [f.name for f in c.fields]
    assert nomes[:2] == ["competencia", "versao"]
    por_nome = {f.name: f for f in c.fields}
    assert por_nome["competencia"].tipo == "date"
    assert por_nome["competencia"].formato == "aaaamm"
    assert por_nome["versao"].tipo == "int64"
    for f in c.fields:
        assert nome_conforma(f.name), f.name
        assert f.description and f.description.rstrip().endswith("."), f.name
        assert f.nome_na_fonte, f.name
        if f.name.startswith(("codigo_", "nome_", "descricao_", "tipo_")):
            assert f.tipo == "string", f.name  # código nunca vira número
        if f.name.startswith("valor_"):
            assert f.tipo == "decimal(14,2)" and f.separador_decimal == ".", f.name
            assert f.unidade == "R$", f.name
        if f.name.startswith("percentual_"):
            assert f.tipo == "float64" and f.separador_decimal == ".", f.name
        if f.name.startswith("quantidade_"):
            assert f.tipo == "int32", f.name
        if f.name.startswith("data_"):
            assert f.tipo == "date" and f.formato == "aaaamm", f.name
    assert any(f.chave_cruzamento for f in c.fields)


def test_nomes_conformados_do_glossario_e_dos_prefixos() -> None:
    campos = {f.name: f for f in contrato("tb_procedimento").fields}
    assert {
        "codigo_procedimento",
        "nome_procedimento",
        "tipo_complexidade",
        "sexo",
        "quantidade_maxima_execucao",
        "idade_minima_meses",
        "valor_servico_hospitalar",
        "valor_servico_ambulatorial",
        "valor_servico_profissional",
        "codigo_financiamento",
        "codigo_rubrica",
        "data_competencia",
    } <= set(campos)
    assert campos["sexo"].tipo == "string"  # M, F, I e N, como a fonte
    assert contrato("tb_cid").fields[-1].name == "quantidade_campos_irradiados"
    assert {f.name: f.tipo for f in contrato("tb_cid").fields}["estadiavel"] == "bool"
    assert {f.name: f.tipo for f in contrato("rl_procedimento_cid").fields}[
        "pode_ser_principal"
    ] == "bool"


# --- conversão -----------------------------------------------------------------------


def _converter(tmp_path: Path, tabelas: dict[str, tuple[str, str]], comp="202610"):
    raw, lake = tmp_path / "raw" / "tabelas", tmp_path / "lake"
    raw.mkdir(parents=True)
    with zipfile.ZipFile(
        raw / f"TabelaUnificada_{comp}_v2610271043@20261028.zip", "w"
    ) as z:
        for nome, (layout, dados) in tabelas.items():
            z.writestr(f"{nome}_layout.txt", layout)
            z.writestr(f"{nome}.txt", dados.encode("latin-1"))
    return converter.convert(tmp_path / "raw", lake), lake


def _arquivo(lake: Path, tabela: str, ano: int = 2026) -> Path:
    return lake / "sigtap" / tabela / f"ano={ano}" / f"{tabela}.parquet"


_PROCEDIMENTO = (
    "Coluna,Tamanho,Inicio,Fim,Tipo\n"
    "CO_PROCEDIMENTO,10,1,10,VARCHAR2\nNO_PROCEDIMENTO,20,11,30,VARCHAR2\n"
    "TP_COMPLEXIDADE,1,31,31,VARCHAR2\nTP_SEXO,1,32,32,VARCHAR2\n"
    "QT_MAXIMA_EXECUCAO,4,33,36,NUMBER\nVL_IDADE_MINIMA,4,37,40,NUMBER\n"
    "VL_IDADE_MAXIMA,4,41,44,NUMBER\nVL_SH,12,45,56,NUMBER\nVL_SA,12,57,68,NUMBER\n"
    "VL_SP,12,69,80,NUMBER\nCO_FINANCIAMENTO,2,81,82,VARCHAR2\nCO_RUBRICA,6,83,88,VARCHAR2\n"
    "DT_COMPETENCIA,6,89,94,CHAR\n"
)
_LINHAS = (
    "0101010010" + "CONSULTA".ljust(20) + "2" + "I" + "0001" + "0000" + "9999"
    + "000000001000" + "000000000000" + "000012345678" + "06" + "      " + "202610\n"
    "0201010020" + "BIÓPSIA".ljust(20) + "3" + "N" + "9999" + "0228" + "1571"
    + "000000000005" + "000000002000" + "000000000000" + "04" + "040032" + "202610\n"
)  # fmt: skip


def test_tipos_nomes_e_valores_da_tabela_de_procedimentos(tmp_path: Path) -> None:
    res, lake = _converter(tmp_path, {"tb_procedimento": (_PROCEDIMENTO, _LINHAS)})

    assert (res.converted, res.errors, res.warnings) == (1, [], [])
    arquivo = _arquivo(lake, "tb_procedimento")
    esquema = {
        f.name: str(f.type) for f in pq.read_schema(arquivo) if f.name != "_origem"
    }
    assert esquema == {
        "competencia": "date32[day]",
        "versao": "int64",
        "codigo_procedimento": "string",
        "nome_procedimento": "string",
        "tipo_complexidade": "string",
        "sexo": "string",
        "quantidade_maxima_execucao": "int32",
        "idade_minima_meses": "int32",
        "idade_maxima_meses": "int32",
        "valor_servico_hospitalar": "decimal128(14, 2)",
        "valor_servico_ambulatorial": "decimal128(14, 2)",
        "valor_servico_profissional": "decimal128(14, 2)",
        "codigo_financiamento": "string",
        "codigo_rubrica": "string",
        "data_competencia": "date32[day]",
        # colunas do contrato que este layout não traz
        "quantidade_dias_permanencia": "int32",
        "quantidade_pontos": "int32",
        "quantidade_tempo_permanencia": "int32",
    }
    for campo in pq.read_schema(arquivo):
        assert not pa.types.is_large_string(campo.type), campo.name
        assert not pa.types.is_null(campo.type), campo.name
        esperado = tipos_logicos_esperados(campo.name)
        if esperado is not None:
            assert tipo_logico_de_arrow(str(campo.type)) in esperado, campo.name
    a, b = pq.read_table(arquivo).to_pylist()
    assert a["codigo_procedimento"] == "0101010010"  # zeros à esquerda
    assert a["valor_servico_hospitalar"] == Decimal("10.00")  # centavos
    assert a["valor_servico_profissional"] == Decimal("123456.78")
    assert b["valor_servico_hospitalar"] == Decimal("0.05")
    assert b["valor_servico_ambulatorial"] == Decimal("20.00")
    assert a["codigo_rubrica"] is None  # campo em branco da fonte
    assert b["codigo_rubrica"] == "040032"
    assert a["data_competencia"] == dt.date(2026, 10, 1)
    assert a["competencia"] == dt.date(2026, 10, 1) and a["versao"] == 2610271043
    assert b["nome_procedimento"] == "BIÓPSIA"
    # 9999 ("não se aplica" da fonte) e 1571 (teto de idade) ficam como estão
    assert (a["idade_maxima_meses"], b["quantidade_maxima_execucao"]) == (9999, 9999)
    assert b["idade_maxima_meses"] == 1571
    assert "mes" not in a  # o mês está em competencia
    assert check_dataset(lake / "sigtap" / "tb_procedimento") == []
    rodape = pq.read_metadata(arquivo).metadata
    assert rodape[b"quantilica.schema_version"] == b"2"
    assert (
        rodape[b"quantilica.contract.sha256"].decode()
        == contrato("tb_procedimento").sha256()
    )
    membros = json.loads(rodape[b"quantilica.members"])
    (entrada,) = membros.values()
    assert (
        entrada["contract_version"] == 2 and entrada["contract_id"] == "tb_procedimento"
    )
    assert entrada["missing_columns"] == [
        "quantidade_dias_permanencia",
        "quantidade_pontos",
        "quantidade_tempo_permanencia",
    ]


def test_valor_que_nao_e_digito_falha_a_competencia_com_a_coluna(
    tmp_path: Path,
) -> None:
    ruim = _LINHAS.replace("000000001000", "0000000X1000", 1)
    res, lake = _converter(tmp_path, {"tb_procedimento": (_PROCEDIMENTO, ruim)})

    assert res.converted == 0
    [erro] = res.errors
    assert "valor_servico_hospitalar" in erro and "0000000X1000" in erro
    assert not _arquivo(lake, "tb_procedimento").exists()


def test_coluna_fora_do_contrato_falha(tmp_path: Path) -> None:
    layout = (
        "Coluna,Tamanho,Inicio,Fim,Tipo\n"
        "CO_GRUPO,2,1,2,VARCHAR2\nCO_NOVA,2,3,4,VARCHAR2\n"
    )
    res, _ = _converter(tmp_path, {"tb_grupo": (layout, "01xx\n")})

    assert res.converted == 0 and "co_nova" in res.errors[0].lower()


def test_flag_so_aceita_s_ou_n(tmp_path: Path) -> None:
    layout = (
        "Coluna,Tamanho,Inicio,Fim,Tipo\nCO_PROCEDIMENTO,10,1,10,VARCHAR2\n"
        "CO_CID,4,11,14,VARCHAR2\nST_PRINCIPAL,1,15,15,CHAR\nDT_COMPETENCIA,6,16,21,CHAR\n"
    )
    boa = "0101010010A00 S202610\n0101010010A01 N202610\n"
    res, lake = _converter(tmp_path / "ok", {"rl_procedimento_cid": (layout, boa)})
    assert (res.converted, res.errors) == (1, [])
    linhas = pq.read_table(_arquivo(lake, "rl_procedimento_cid")).to_pylist()
    assert [r["pode_ser_principal"] for r in linhas] == [True, False]
    assert [r["codigo_cid"] for r in linhas] == ["A00", "A01"]

    res, _ = _converter(
        tmp_path / "ruim",
        {"rl_procedimento_cid": (layout, "0101010010A00 X202610\n")},
    )
    assert res.converted == 0 and "pode_ser_principal" in res.errors[0]


def test_indicador_do_cid_principal_sai_como_pode_ser_principal(tmp_path: Path) -> None:
    """``cid_principal`` é código em texto noutras fontes; aqui é um sim/não."""
    nomes = {f.name for f in contrato("rl_procedimento_cid").fields}
    assert "pode_ser_principal" in nomes and "cid_principal" not in nomes
    layout = (
        "Coluna,Tamanho,Inicio,Fim,Tipo\nCO_PROCEDIMENTO,10,1,10,VARCHAR2\n"
        "CO_CID,4,11,14,VARCHAR2\nST_PRINCIPAL,1,15,15,CHAR\nDT_COMPETENCIA,6,16,21,CHAR\n"
    )
    res, lake = _converter(
        tmp_path, {"rl_procedimento_cid": (layout, "0101010010A00 S202610\n")}
    )
    assert (res.converted, res.errors) == (1, [])
    esquema = pq.read_schema(_arquivo(lake, "rl_procedimento_cid"))
    assert esquema.field("pode_ser_principal").type == pa.bool_()
    assert "cid_principal" not in esquema.names


def test_percentual_e_decimal_com_duas_casas_implicitas(tmp_path: Path) -> None:
    layout = (
        "Coluna,Tamanho,Inicio,Fim,Tipo\nCO_PROCEDIMENTO,10,1,10,VARCHAR2\n"
        "CO_HABILITACAO,4,11,14,VARCHAR2\nVL_PERCENTUAL_SH,7,15,21,NUMBER\n"
        "VL_PERCENTUAL_SA,7,22,28,NUMBER\nVL_PERCENTUAL_SP,7,29,35,NUMBER\n"
    )
    dados = "010101001027010002000000000000031300\n"
    res, lake = _converter(tmp_path, {"rl_procedimento_incremento": (layout, dados)})

    assert (res.converted, res.errors) == (1, [])
    (linha,) = pq.read_table(_arquivo(lake, "rl_procedimento_incremento")).to_pylist()
    assert linha["percentual_servico_hospitalar"] == 20.0
    assert linha["percentual_servico_ambulatorial"] == 0.0
    assert linha["percentual_servico_profissional"] == pytest.approx(31.3)
    assert linha["codigo_habilitacao"] == "2701"


def test_com_ponto_poe_a_escala_implicita_e_nao_mexe_no_lixo() -> None:
    assert _com_ponto("000000001234", 2) == "0000000012.34"
    assert _com_ponto("5", 2) == "0.05"
    assert _com_ponto("12", 2) == "0.12"
    assert _com_ponto("12a4", 2) == "12a4"  # o contrato recusa, não vira número


def test_segunda_execucao_pula_e_contrato_novo_reconverte(tmp_path: Path) -> None:
    res, lake = _converter(tmp_path, {"tb_procedimento": (_PROCEDIMENTO, _LINHAS)})
    assert res.converted == 1
    assert converter.convert(tmp_path / "raw", lake).skipped == 1
