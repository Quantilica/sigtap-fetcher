"""Tests for SigtapClient."""

from __future__ import annotations

import datetime as dt
import logging
from unittest.mock import MagicMock

import pytest
from quantilica.core.exceptions import FetchError

from sigtap_fetcher.client import SigtapClient, parse_list_line


def test_list_remote_files() -> None:
    """Test parsing and filtering of remote FTP listings."""
    mock_ftp = MagicMock()
    mock_ftp.list_files.return_value = [
        {
            "name": "TabelaUnificada_200801.zip",
            "is_dir": False,
            "full_path": "/pub/sistemas/tup/downloads/TabelaUnificada_200801.zip",
        },
        {
            "name": "TabelaUnificada_201605_v1.zip",
            "is_dir": False,
            "full_path": "/pub/sistemas/tup/downloads/TabelaUnificada_201605_v1.zip",
        },
        {
            "name": "TabelaUnificada_201605_v2.zip",
            "is_dir": False,
            "full_path": "/pub/sistemas/tup/downloads/TabelaUnificada_201605_v2.zip",
        },
        {
            "name": "outros_documentos.pdf",
            "is_dir": False,
            "full_path": "/pub/sistemas/tup/downloads/outros_documentos.pdf",
        },
        {
            "name": "downloads",
            "is_dir": True,
            "full_path": "/pub/sistemas/tup/downloads/downloads",
        },
    ]

    client = SigtapClient(client=mock_ftp)
    files = client.list_remote_files()
    assert len(files) == 3
    assert files[0]["competencia"] == "200801"
    assert files[0]["version"] == 0
    assert files[1]["competencia"] == "201605"
    assert files[1]["version"] == 1
    assert files[2]["competencia"] == "201605"
    assert files[2]["version"] == 2
    assert files[0]["path"].endswith("TabelaUnificada_200801.zip")


def _item(nome: str) -> dict:
    return {"name": nome, "is_dir": False, "full_path": f"/pub/{nome}"}


def test_nomes_fora_do_padrao_com_o_prefixo_sao_avisados(caplog) -> None:
    """Parte da lista reconhecida, parte com o prefixo e fora do padrão: aviso."""
    mock_ftp = MagicMock()
    mock_ftp.list_files.return_value = [
        _item("TabelaUnificada_202610_v2610231231.zip"),
        *[_item(f"TabelaUnificada_2026-{m:02d}.zip") for m in range(1, 8)],
        _item("Mapeamento_TUSS_SIGTAP.zip"),
    ]

    with caplog.at_level(logging.WARNING, logger="sigtap_fetcher.client"):
        files = SigtapClient(client=mock_ftp).list_remote_files()

    assert len(files) == 1
    avisos = [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING]
    assert len(avisos) == 1
    assert "7 arquivo(s)" in avisos[0]
    assert "TabelaUnificada_2026-01.zip" in avisos[0]
    assert "TabelaUnificada_2026-07.zip" not in avisos[0]  # só os primeiros exemplos
    assert "Mapeamento_TUSS_SIGTAP.zip" not in avisos[0]


def test_nenhum_nome_reconhecido_com_o_prefixo_e_erro() -> None:
    """A fonte mudou o padrão: erro (saída != 0), não catálogo vazio com saída 0."""
    mock_ftp = MagicMock()
    mock_ftp.list_files.return_value = [
        _item("TabelaUnificada_2026-05.zip"),
        _item("TabelaUnificada_2026-06.zip"),
        _item("Mapeamento_TUSS_SIGTAP.zip"),
    ]
    with pytest.raises(FetchError) as info:
        SigtapClient(client=mock_ftp).list_remote_files()
    assert "TabelaUnificada_2026-05.zip" in str(info.value)


def test_listagem_real_nao_avisa_nem_falha(caplog) -> None:
    """Lista como a do FTP: tabelas em padrão, o mapeamento TUSS e um PDF."""
    mock_ftp = MagicMock()
    mock_ftp.list_files.return_value = [
        _item("TabelaUnificada_200801.zip"),
        _item("TabelaUnificada_201605_v1.zip"),
        _item("TabelaUnificada_202610_v2610231231.zip"),
        _item("Mapeamento_TUSS_SIGTAP.zip"),
        _item("leiame.pdf"),
    ]
    with caplog.at_level(logging.WARNING, logger="sigtap_fetcher.client"):
        files = SigtapClient(client=mock_ftp).list_remote_files()
    assert len(files) == 3
    assert not [r for r in caplog.records if r.levelno >= logging.WARNING]


def test_so_nomes_estranhos_sem_o_prefixo_nao_falha_nem_avisa(caplog) -> None:
    """Sem nenhum prefixo de tabela não há o que acusar (pasta de outra coisa)."""
    mock_ftp = MagicMock()
    mock_ftp.list_files.return_value = [_item("Mapeamento_TUSS_SIGTAP.zip")]
    with caplog.at_level(logging.WARNING, logger="sigtap_fetcher.client"):
        assert SigtapClient(client=mock_ftp).list_remote_files() == []
    assert not caplog.records


def test_parse_list_line_size_and_dates() -> None:
    today = dt.date(2026, 11, 5)
    old = "-rwxrwxr-x 1 ftp ftp 806021 Jan 08  2009 TabelaUnificada_200801.zip"
    recent = "-rwxr-xr-x 1 ftp ftp 23061985 Oct 27 10:43 TabelaUnificada_202610.zip"
    future = "-rwxr-xr-x    1 ftp      ftp       10 Dec 30 10:43 x.zip"
    assert parse_list_line(old, today) == (806021, dt.date(2009, 1, 8))
    assert parse_list_line(recent, today) == (23061985, dt.date(2026, 10, 27))
    assert parse_list_line(future, today) == (10, dt.date(2025, 12, 30))
    assert parse_list_line("lixo", today) == (None, None)


def test_list_remote_files_reads_size_and_mtime_from_raw() -> None:
    mock_ftp = MagicMock()
    mock_ftp.list_files.return_value = [
        {
            "name": "TabelaUnificada_200801.zip",
            "is_dir": False,
            "raw": "-rwxrwxr-x 1 ftp ftp 806021 Jan 08  2009 x.zip",
        }
    ]
    (f,) = SigtapClient(client=mock_ftp).list_remote_files()
    assert f["size"] == 806021
    assert f["mtime"] == dt.date(2009, 1, 8)
