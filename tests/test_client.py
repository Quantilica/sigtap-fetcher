"""Tests for SigtapClient."""

from __future__ import annotations

import datetime as dt
import logging
from unittest.mock import MagicMock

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


def test_nomes_fora_do_padrao_sao_avisados_com_contagem_e_exemplos(
    caplog,
) -> None:
    """Se a fonte mudar o padrão do nome, a listagem vazia não passa em silêncio."""
    mock_ftp = MagicMock()
    mock_ftp.list_files.return_value = [
        _item(f"SIGTAP_2026{m:02d}.zip") for m in range(1, 8)
    ] + [_item("TabelaUnificada_2026-05.zip"), _item("leiame.pdf")]

    with caplog.at_level(logging.WARNING, logger="sigtap_fetcher.client"):
        files = SigtapClient(client=mock_ftp).list_remote_files()

    assert files == []
    avisos = [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING]
    assert len(avisos) == 1
    assert "8 arquivo(s)" in avisos[0]  # o PDF não conta
    assert "SIGTAP_202601.zip" in avisos[0]
    assert "leiame.pdf" not in avisos[0]
    assert "SIGTAP_202607.zip" not in avisos[0]  # só os primeiros exemplos


def test_listagem_normal_nao_avisa(caplog) -> None:
    mock_ftp = MagicMock()
    mock_ftp.list_files.return_value = [
        _item("TabelaUnificada_202610_v2610231231.zip"),
        _item("leiame.pdf"),
    ]
    with caplog.at_level(logging.WARNING, logger="sigtap_fetcher.client"):
        files = SigtapClient(client=mock_ftp).list_remote_files()
    assert len(files) == 1
    assert not [r for r in caplog.records if r.levelno >= logging.WARNING]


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
