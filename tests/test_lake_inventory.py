"""``inventory()``: o ZIP que o convert escolhe espera Parquet; o resto é superado."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

import pyarrow.parquet as pq

from sigtap_fetcher.lake import converter

_LAYOUT = "Coluna,Tamanho,Inicio,Fim,Tipo\nCO_GRUPO,2,1,2,VARCHAR2\n"


def _zip(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("tb_grupo_layout.txt", _LAYOUT)
        zf.writestr("tb_grupo.txt", b"01\n02\n")


def _plano(raw: Path) -> dict[str, str | None]:
    plano = {
        p.path.relative_to(raw).as_posix(): p.skip_reason
        for p in converter.inventory(raw)
    }
    assert all(p.dataset is None for p in converter.inventory(raw))
    return plano


def _bruto(raw: Path, *nomes: str) -> Path:
    for nome in nomes:
        _zip(raw / "tabelas" / nome)
    return raw


def test_uma_versao_por_competencia_espera_parquet(tmp_path: Path) -> None:
    raw = _bruto(
        tmp_path / "raw",
        "TabelaUnificada_202601@20260301.zip",
        "TabelaUnificada_202602@20260301.zip",
    )
    assert _plano(raw) == {
        "tabelas/TabelaUnificada_202601@20260301.zip": None,
        "tabelas/TabelaUnificada_202602@20260301.zip": None,
    }


def test_tres_versoes_so_a_mais_recente_espera_parquet(tmp_path: Path) -> None:
    raw = _bruto(
        tmp_path / "raw",
        "TabelaUnificada_202607_v2610231237@20261105.zip",
        "TabelaUnificada_202607_v2612081047@20261208.zip",
        "TabelaUnificada_202607_v2612111230@20261211.zip",
        "TabelaUnificada_202608@20261105.zip",
    )
    plano = _plano(raw)
    assert (
        plano["tabelas/TabelaUnificada_202607_v2610231237@20261105.zip"] == "superado"
    )
    assert (
        plano["tabelas/TabelaUnificada_202607_v2612081047@20261208.zip"] == "superado"
    )
    assert plano["tabelas/TabelaUnificada_202607_v2612111230@20261211.zip"] is None
    assert plano["tabelas/TabelaUnificada_202608@20261105.zip"] is None


def test_sufixo_v_decide_antes_do_carimbo(tmp_path: Path) -> None:
    # Sem sufixo (versão 0) com carimbo novo perde para a versão com sufixo e
    # carimbo antigo; com a mesma versão, o carimbo maior vence.
    raw = _bruto(
        tmp_path / "raw",
        "TabelaUnificada_202501@20261211.zip",
        "TabelaUnificada_202501_v2501011000@20250102.zip",
        "TabelaUnificada_202502_v2502011000@20250201.zip",
        "TabelaUnificada_202502_v2502011000@20261201.zip",
    )
    plano = _plano(raw)
    assert plano["tabelas/TabelaUnificada_202501@20261211.zip"] == "superado"
    assert plano["tabelas/TabelaUnificada_202501_v2501011000@20250102.zip"] is None
    assert (
        plano["tabelas/TabelaUnificada_202502_v2502011000@20250201.zip"] == "superado"
    )
    assert plano["tabelas/TabelaUnificada_202502_v2502011000@20261201.zip"] is None


def test_mesma_escolha_do_convert(tmp_path: Path) -> None:
    raw = _bruto(
        tmp_path / "raw",
        "TabelaUnificada_202607_v2610231237@20261105.zip",
        "TabelaUnificada_202607_v2612111230@20261211.zip",
        "TabelaUnificada_202608@20260901.zip",
        "TabelaUnificada_202608@20261211.zip",
    )
    res = converter.convert(raw, tmp_path / "lake")
    assert not res.errors
    origens = {
        membro["origin_file"]
        for arquivo in (tmp_path / "lake").rglob("*.parquet")
        for membro in json.loads(
            pq.ParquetFile(arquivo).schema_arrow.metadata[b"quantilica.members"]
        ).values()
    }
    esperados = {p.path.name for p in converter.inventory(raw) if p.skip_reason is None}
    # O que o inventário espera é exatamente o que o convert gravou.
    assert (
        esperados
        == origens
        == {
            "TabelaUnificada_202607_v2612111230@20261211.zip",
            "TabelaUnificada_202608@20261211.zip",
        }
    )


def test_sidecars_e_nao_zip_e_pasta_ausente(tmp_path: Path) -> None:
    raw = _bruto(tmp_path / "raw", "TabelaUnificada_202601@20260301.zip")
    (raw / "tabelas" / "TabelaUnificada_202601@20260301.zip.manifest.json").write_text(
        "{}"
    )
    (raw / "tabelas" / "LEIAME.pdf").write_bytes(b"%PDF")
    plano = _plano(raw)
    assert "tabelas/TabelaUnificada_202601@20260301.zip.manifest.json" not in plano
    assert plano["tabelas/LEIAME.pdf"] == "nao_tabular"
    assert plano["tabelas/TabelaUnificada_202601@20260301.zip"] is None
    assert converter.inventory(tmp_path / "nao-existe") == []


def test_sem_subpasta_tabelas(tmp_path: Path) -> None:
    raw = tmp_path / "raw"
    _zip(raw / "TabelaUnificada_202601@20260101.zip")
    _zip(raw / "TabelaUnificada_202601@20260301.zip")
    assert _plano(raw) == {
        "TabelaUnificada_202601@20260101.zip": "superado",
        "TabelaUnificada_202601@20260301.zip": None,
    }


def test_nome_fora_do_padrao_segue_esperando_parquet(tmp_path: Path) -> None:
    # O convert o recusa com erro; o inventário não o esconde como superado.
    raw = _bruto(
        tmp_path / "raw",
        "TabelaUnificada_202601@20260301.zip",
        "copia de TabelaUnificada.zip",
    )
    plano = _plano(raw)
    assert plano["tabelas/copia de TabelaUnificada.zip"] is None
