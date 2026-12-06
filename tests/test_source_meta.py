"""A data do LIST chega ao ``download_with_manifest`` do FTP como metadado."""

from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Any

import pytest
from quantilica.cli.sdk import FetcherApp

from sigtap_fetcher import catalog
from sigtap_fetcher.plugin import fetcher

pytestmark = pytest.mark.skipif(
    not hasattr(FetcherApp, "_source_origin_kwargs"),
    reason="exige um quantilica-cli que repassa os metadados da origem",
)


class _FtpSignatureClient:
    """Assinatura do ``FtpClient.download_with_manifest`` (core 0.29)."""

    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    def download_with_manifest(
        self,
        url,
        target_path,
        *,
        source_id,
        dataset_id,
        producer,
        force=False,
        metadata=None,
        progress=None,
        remote_size=None,
        remote_modified=None,
        source_modified=None,
        modified_source=None,
    ):
        self.calls.append(
            {
                "remote_size": remote_size,
                "remote_modified": remote_modified,
                "source_modified": source_modified,
                "modified_source": modified_source,
            }
        )
        return Path(target_path)


def test_sync_repassa_a_data_do_list_sem_ligar_a_dica_de_frescor(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(catalog, "_REMOTE_CACHE", None)
    monkeypatch.setattr(
        "sigtap_fetcher.client.SigtapClient.list_remote_files",
        lambda self: [
            {
                "filename": "TabelaUnificada_202502_v2504011200.zip",
                "competencia": "202502",
                "version": 2504011200,
                "size": 3,
                "mtime": dt.date(2025, 4, 2),
                "path": "/x/TabelaUnificada_202502_v2504011200.zip",
            }
        ],
    )
    (entry,) = catalog.list_datasets()
    client = _FtpSignatureClient()
    monkeypatch.setattr(fetcher, "client", client)
    fetcher.download_entry(entry, tmp_path)
    (call,) = client.calls
    assert call["source_modified"] == dt.datetime(2025, 4, 2, tzinfo=dt.UTC)
    assert call["modified_source"] == "list"
    assert call["remote_size"] is None
    assert call["remote_modified"] is None
