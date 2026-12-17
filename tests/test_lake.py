"""Tests for SIGTAP lake conversion."""

from __future__ import annotations

import shutil
from decimal import Decimal
from pathlib import Path

import polars as pl
from quantilica.analytics.lake import check_dataset

from sigtap_fetcher.lake import converter

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def test_converter_metadata() -> None:
    """Test converter datasets."""
    assert converter.source_id == "sigtap"
    assert "tb_procedimento" in converter.datasets()
    assert "tb_grupo" in converter.datasets()


def test_convert_sigtap_zip_fixtures(tmp_path: Path) -> None:
    """Test converting real minimal SIGTAP ZIP fixtures into Hive Parquet Lake."""
    raw_dir = tmp_path / "raw" / "tabelas"
    raw_dir.mkdir(parents=True)
    lake_dir = tmp_path / "lake"
    lake_dir.mkdir(parents=True)

    # Copy the 3 competence ZIPs
    comps = ["200801", "201605", "202610"]
    for comp in comps:
        src = FIXTURES_DIR / f"TabelaUnificada_{comp}.zip"
        assert src.is_file()
        shutil.copy2(src, raw_dir / f"TabelaUnificada_{comp}@20261101.zip")

    # Run conversion
    res = converter.convert(tmp_path / "raw", lake_dir)
    assert not res.errors, f"Errors: {res.errors}"
    assert res.converted >= 15  # 5 tables x 3 competences
    assert res.skipped == 0

    # Verify check_dataset passes on tb_procedimento and tb_grupo
    for t_name in (
        "tb_procedimento",
        "tb_grupo",
        "tb_sub_grupo",
        "tb_forma_organizacao",
        "tb_rubrica",
    ):
        ds_dir = lake_dir / "sigtap" / t_name
        assert ds_dir.is_dir()
        errors = check_dataset(ds_dir)
        assert not errors, f"check_dataset failed for {t_name}: {errors}"

    # Verify centavos conversion on tb_procedimento: 1000 cents must be 10.00
    df_proc = pl.read_parquet(lake_dir / "sigtap" / "tb_procedimento/**/*.parquet")
    assert "valor_servico_hospitalar" in df_proc.columns
    # 0000001000 / 100 = 10.0
    val_10 = df_proc.filter(pl.col("codigo_procedimento") == "0101010010")[
        "valor_servico_hospitalar"
    ][0]
    assert val_10 == Decimal("10.00")

    # Second conversion skips current files
    res2 = converter.convert(tmp_path / "raw", lake_dir)
    assert not res2.errors
    assert res2.skipped >= 15


def test_table_without_layout_is_an_error_not_first_table_layout(
    tmp_path: Path,
) -> None:
    """Regressão A5: sem `*_layout`, a tabela usava o layout da primeira tabela."""
    import zipfile

    raw = tmp_path / "raw" / "tabelas"
    raw.mkdir(parents=True)
    with zipfile.ZipFile(raw / "TabelaUnificada_202610@20261101.zip", "w") as zf:
        zf.writestr(
            "tb_grupo_layout.txt", "CO_GRUPO,2,1,2,CHAR\nNO_GRUPO,10,3,12,CHAR\n"
        )
        zf.writestr("tb_grupo.txt", "01ACOES     \n")
        # tb_sub_grupo sem tb_sub_grupo_layout.txt
        zf.writestr("tb_sub_grupo.txt", "0101ABCDEFGH\n")
    lake = tmp_path / "lake"
    res = converter.convert(tmp_path / "raw", lake)

    assert res.converted == 1  # só tb_grupo
    assert len(res.errors) == 1
    assert "tb_sub_grupo" in res.errors[0] and "layout" in res.errors[0]
    assert not (lake / "sigtap" / "tb_sub_grupo").exists()


def _zip(path: Path, tabelas: dict[str, tuple[str, str]], extra: dict | None = None):
    import zipfile

    with zipfile.ZipFile(path, "w") as zf:
        for nome, (layout, dados) in tabelas.items():
            zf.writestr(f"{nome}_layout.txt", layout)
            zf.writestr(f"{nome}.txt", dados.encode("latin-1"))
        for nome, conteudo in (extra or {}).items():
            zf.writestr(nome, conteudo)


_GRUPO = ("Coluna,Tamanho,Inicio,Fim,Tipo\nCO_GRUPO,2,1,2,VARCHAR2\n", "01\n02\n")


def test_so_a_versao_vigente_de_cada_competencia(tmp_path: Path) -> None:
    """select_current agrupava por chave com `_v`: duas versoes da mesma
    competencia viravam duas partidas vigentes."""
    raw = tmp_path / "raw" / "tabelas"
    raw.mkdir(parents=True)
    velha = raw / "TabelaUnificada_202610_v2610011000@20261002.zip"
    nova = raw / "TabelaUnificada_202610_v2610271043@20261028.zip"
    _zip(
        velha,
        {
            "tb_grupo": (
                "Coluna,Tamanho,Inicio,Fim,Tipo\nCO_GRUPO,2,1,2,VARCHAR2\n",
                "01\n",
            )
        },
    )
    _zip(nova, {"tb_grupo": _GRUPO})
    lake = tmp_path / "lake"
    res = converter.convert(tmp_path / "raw", lake)
    assert not res.errors
    assert res.converted == 1  # so a versao vigente
    df = pl.read_parquet(lake / "sigtap" / "tb_grupo" / "**" / "*.parquet")
    assert df["versao"].unique().to_list() == [2610271043]
    assert df.height == 2


def test_coluna_esparsa_nao_quebra_a_inferencia(tmp_path: Path) -> None:
    """Coluna vazia nas primeiras 100 linhas virava tipo Null e quebrava no 1o
    valor texto (rl_procedimento_habilitacao no SIGTAP real)."""
    layout = (
        "Coluna,Tamanho,Inicio,Fim,Tipo\n"
        "CO_PROCEDIMENTO,2,1,2,VARCHAR2\nNU_GRUPO_HABILITACAO,4,3,6,VARCHAR2\n"
    )
    linhas = "".join(f"{i % 90 + 10:02d}    \n" for i in range(150)) + "990001\n"
    raw = tmp_path / "raw" / "tabelas"
    raw.mkdir(parents=True)
    _zip(
        raw / "TabelaUnificada_202610_v2610271043@20261028.zip",
        {"rl_procedimento_habilitacao": (layout, linhas)},
    )
    lake = tmp_path / "lake"
    res = converter.convert(tmp_path / "raw", lake)
    assert not res.errors, res.errors
    df = pl.read_parquet(
        lake / "sigtap" / "rl_procedimento_habilitacao" / "**" / "*.parquet"
    )
    assert df.height == 151
    assert df["codigo_grupo_habilitacao"].null_count() == 150
    assert "0001" in df["codigo_grupo_habilitacao"].to_list()


def test_arquivos_auxiliares_do_zip_nao_viram_tabela(tmp_path: Path) -> None:
    """LEIA_ME.TXT e o layout.txt consolidado nao sao tabelas."""
    raw = tmp_path / "raw" / "tabelas"
    raw.mkdir(parents=True)
    _zip(
        raw / "TabelaUnificada_202610_v2610271043@20261028.zip",
        {"tb_grupo": _GRUPO},
        {
            "LEIA_ME.TXT": "leia-me",
            "layout.txt": (
                "tb_grupo\nColuna,Tamanho,Inicio,Fim,Tipo\nCO_GRUPO,2,1,2,VARCHAR2\n"
            ),
        },
    )
    lake = tmp_path / "lake"
    res = converter.convert(tmp_path / "raw", lake)
    assert not res.errors, res.errors
    assert sorted(p.name for p in (lake / "sigtap").iterdir()) == ["tb_grupo"]


def test_idade_e_contagem_nao_dividem_por_100(tmp_path: Path) -> None:
    layout = (
        "Coluna,Tamanho,Inicio,Fim,Tipo\n"
        "CO_PROCEDIMENTO,2,1,2,VARCHAR2\nVL_IDADE_MINIMA,4,3,6,NUMBER\n"
        "VL_SH,6,7,12,NUMBER\n"
    )
    raw = tmp_path / "raw" / "tabelas"
    raw.mkdir(parents=True)
    _zip(
        raw / "TabelaUnificada_202610_v2610271043@20261028.zip",
        {"tb_procedimento": (layout, "010012001000\n")},
    )
    lake = tmp_path / "lake"
    res = converter.convert(tmp_path / "raw", lake)
    assert not res.errors, res.errors
    df = pl.read_parquet(lake / "sigtap" / "tb_procedimento" / "**" / "*.parquet")
    assert df["idade_minima_meses"][0] == 12  # meses, nao centavos
    assert df["valor_servico_hospitalar"][0] == Decimal("10.00")  # centavos


def test_datasets_cobre_as_40_tabelas_gravadas() -> None:
    from sigtap_fetcher.constants import ALL_TABLES, NAO_DECLARADAS

    assert len(ALL_TABLES) == 40 == len(set(ALL_TABLES))
    assert set(converter.datasets()) == set(ALL_TABLES)
    assert "tb_sub_grupo" in ALL_TABLES and "rl_procedimento_cid" in ALL_TABLES
    assert NAO_DECLARADAS == {"rl_procedimento_tuss"}
    assert not NAO_DECLARADAS & set(ALL_TABLES)


_LAYOUT_TUSS = (
    "Coluna,Tamanho,Inicio,Fim,Tipo\n"
    "CO_PROCEDIMENTO,10,1,10,VARCHAR2\nCO_TUSS,10,11,20,VARCHAR2\n"
)


def test_tabela_nao_declarada_vazia_passa_sem_gravar(tmp_path: Path) -> None:
    raw = tmp_path / "raw" / "tabelas"
    raw.mkdir(parents=True)
    _zip(
        raw / "TabelaUnificada_202610_v2610271043@20261028.zip",
        {"rl_procedimento_tuss": (_LAYOUT_TUSS, "")},
    )
    lake = tmp_path / "lake"
    res = converter.convert(tmp_path / "raw", lake)
    assert not res.errors, res.errors
    assert not (lake / "sigtap" / "rl_procedimento_tuss").exists()


def test_tabela_nao_declarada_com_linhas_e_erro_e_nao_grava(tmp_path: Path) -> None:
    raw = tmp_path / "raw" / "tabelas"
    raw.mkdir(parents=True)
    _zip(
        raw / "TabelaUnificada_202610_v2610271043@20261028.zip",
        {"rl_procedimento_tuss": (_LAYOUT_TUSS, "01010101010000000001\n")},
    )
    lake = tmp_path / "lake"
    res = converter.convert(tmp_path / "raw", lake)
    assert len(res.errors) == 1
    assert "rl_procedimento_tuss" in res.errors[0]
    assert "nao esta declarado" in res.errors[0]
    assert "TabelaUnificada_202610" in res.errors[0]
    assert not (lake / "sigtap" / "rl_procedimento_tuss").exists()
    # Pedida pelo nome, a conferencia vale; outra tabela pedida nao a aciona.
    res = converter.convert(tmp_path / "raw", lake, datasets=["rl_procedimento_tuss"])
    assert len(res.errors) == 1
    res = converter.convert(tmp_path / "raw", lake, datasets=["tb_grupo"])
    assert not res.errors, res.errors


def test_percentual_tem_duas_casas(tmp_path: Path) -> None:
    layout = (
        "Coluna,Tamanho,Inicio,Fim,Tipo\n"
        "CO_PROCEDIMENTO,2,1,2,VARCHAR2\nVL_PERCENTUAL_SH,7,3,9,NUMBER\n"
    )
    raw = tmp_path / "raw" / "tabelas"
    raw.mkdir(parents=True)
    _zip(
        raw / "TabelaUnificada_202610_v2610271043@20261028.zip",
        {"rl_procedimento_incremento": (layout, "010002000\n")},
    )
    lake = tmp_path / "lake"
    res = converter.convert(tmp_path / "raw", lake)
    assert not res.errors, res.errors
    df = pl.read_parquet(
        lake / "sigtap" / "rl_procedimento_incremento" / "**" / "*.parquet"
    )
    assert df["percentual_servico_hospitalar"][0] == 20.0


_L2 = (
    "Coluna,Tamanho,Inicio,Fim,Tipo\n"
    "CO_REGRA_CONDICIONADA,2,1,2,VARCHAR2\nNO_REGRA_CONDICIONADA,2,3,4,VARCHAR2\n"
)
_L3 = _L2 + "DS_REGRA_CONDICIONADA,2,5,6,VARCHAR2\n"


def _zip_sem_layout(path: Path, tabela: str, dados: str, com: dict | None = None):
    import zipfile

    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr(f"{tabela}.txt", dados.encode("latin-1"))
        for nome, (layout, d) in (com or {}).items():
            zf.writestr(f"{nome}_layout.txt", layout)
            zf.writestr(f"{nome}.txt", d.encode("latin-1"))


def test_layout_ausente_usa_o_da_competencia_mais_proxima(tmp_path: Path) -> None:
    """ZIPs antigos (201412...) sem tb_regra_condicionada_layout.txt: usa o layout
    da competencia mais proxima que o traga, com aviso, e confere a largura."""
    raw = tmp_path / "raw" / "tabelas"
    raw.mkdir(parents=True)
    tabela = "tb_regra_condicionada"
    _zip_sem_layout(raw / "TabelaUnificada_201412@20261101.zip", tabela, "aabb\nccdd\n")
    # a mais proxima (3 meses depois) tem layout de 4 colunas de largura
    _zip(raw / "TabelaUnificada_201503@20261101.zip", {tabela: (_L2, "eeff\n")})
    # a distante traz um layout diferente (6): nao pode ser a escolhida
    _zip(raw / "TabelaUnificada_202610@20261101.zip", {tabela: (_L3, "gghhii\n")})
    lake = tmp_path / "lake"
    res = converter.convert(tmp_path / "raw", lake)
    assert res.errors == [], res.errors
    old = pl.read_parquet(lake / "sigtap" / tabela / "ano=2014" / "*.parquet").filter(
        pl.col("competencia").dt.month() == 12
    )
    assert old.height == 2
    assert old["codigo_regra_condicionada"].to_list() == ["aa", "cc"]
    assert old["nome_regra_condicionada"].to_list() == ["bb", "dd"]
    # nao e o layout de 202610: a coluna fica nula, nao ganha os valores dele
    assert old["descricao_regra_condicionada"].to_list() == [None, None]


def test_layout_candidatos_ordenam_por_competencia_nao_pelo_sufixo_de_versao() -> None:
    """A ordem do fallback e a competencia (AAAAMM); o sufixo `_v` nao conta."""
    from sigtap_fetcher.lake import _layout_candidates

    zips = [
        ("201501", Path("TabelaUnificada_201501_v9999123123@20261201.zip")),
        ("201504", Path("TabelaUnificada_201504_v0001010000@20261201.zip")),
        ("201502", Path("TabelaUnificada_201502_v0500000000@20261201.zip")),
        # o alvo nao entra na lista
        ("201503", Path("TabelaUnificada_201503@20261201.zip")),
    ]
    ordem = [c for c, _ in _layout_candidates("201503", zips)]
    # vizinha (distancia 1) primeiro; no empate, a anterior antes da posterior
    assert ordem == ["201502", "201504", "201501"]


def test_layout_emprestado_nao_segue_o_sufixo_de_versao(tmp_path: Path) -> None:
    """Sufixo `_v` e competencia em desacordo: vence a competencia vizinha.

    O alvo 201503 nao traz layout. A vizinha 201504 tem versao baixa e layout de
    4 colunas; as distantes 201501 (versao minima) e 201412 (versao alta) trazem
    layout de 6. Ordenar pelo sufixo escolheria uma das distantes, de largura
    incompativel; pela competencia, a vizinha.
    """
    raw = tmp_path / "raw" / "tabelas"
    raw.mkdir(parents=True)
    tabela = "tb_regra_condicionada"
    _zip_sem_layout(raw / "TabelaUnificada_201503@20261201.zip", tabela, "aabb\n")
    _zip(
        raw / "TabelaUnificada_201504_v0001010000@20261201.zip",
        {tabela: (_L2, "eeff\n")},
    )
    _zip(
        raw / "TabelaUnificada_201501_v0000010000@20261201.zip",
        {tabela: (_L3, "gghhii\n")},
    )
    _zip(
        raw / "TabelaUnificada_201412_v9999123123@20261201.zip",
        {tabela: (_L3, "jjkkll\n")},
    )
    lake = tmp_path / "lake"
    res = converter.convert(tmp_path / "raw", lake)
    assert res.errors == [], res.errors
    alvo = pl.read_parquet(lake / "sigtap" / tabela / "ano=2015" / "*.parquet").filter(
        pl.col("competencia").dt.month() == 3
    )
    assert alvo.height == 1
    assert alvo["codigo_regra_condicionada"].to_list() == ["aa"]
    assert alvo["nome_regra_condicionada"].to_list() == ["bb"]
    # nao veio o layout de 6 colunas
    assert alvo["descricao_regra_condicionada"].to_list() == [None]


def test_layout_emprestado_incompativel_e_erro(tmp_path: Path) -> None:
    raw = tmp_path / "raw" / "tabelas"
    raw.mkdir(parents=True)
    tabela = "tb_regra_condicionada"
    _zip_sem_layout(raw / "TabelaUnificada_201412@20261101.zip", tabela, "aabbcc\n")
    _zip(raw / "TabelaUnificada_201503@20261101.zip", {tabela: (_L2, "eeff\n")})
    res = converter.convert(tmp_path / "raw", tmp_path / "lake")
    assert len(res.errors) == 1
    assert "201412" in res.errors[0] and "incompat" in res.errors[0]
    assert not (tmp_path / "lake" / "sigtap" / tabela / "ano=2014").exists()
