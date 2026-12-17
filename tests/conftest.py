"""Pytest configuration and fixtures for sigtap-fetcher."""

from __future__ import annotations

import builtins
import io
import zipfile
from pathlib import Path

import pytest
import quantilica.core.manifests as manifests_mod

_ZipFile = zipfile.ZipFile  # antes de qualquer espiao trocar o nome


@pytest.fixture
def bruto_lido(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Registra todo ``open``/``io.open``/``Path.open`` de arquivo do bruto (menos o
    sidecar, lido de propósito) e todo hash do bruto feito lendo o arquivo."""
    vistas: list[str] = []
    original_open = builtins.open
    original_io_open = io.open
    original_path_open = Path.open
    original_hash = manifests_mod.sha256_file

    def do_bruto(arquivo) -> bool:  # noqa: ANN001
        nome = str(arquivo)
        return "/raw/" in nome and not nome.endswith(".manifest.json")

    def open_espia(file, *args, **kwargs):  # noqa: ANN001, ANN002, ANN003, ANN202
        if do_bruto(file):
            vistas.append(f"open:{Path(file).name}")
        return original_open(file, *args, **kwargs)

    def io_open_espia(file, *args, **kwargs):  # noqa: ANN001, ANN002, ANN003, ANN202
        if do_bruto(file):
            vistas.append(f"io.open:{Path(file).name}")
        return original_io_open(file, *args, **kwargs)

    def path_open_espia(self, *args, **kwargs):  # noqa: ANN001, ANN002, ANN003, ANN202
        if do_bruto(self):
            vistas.append(f"Path.open:{self.name}")
        return original_path_open(self, *args, **kwargs)

    def hash_espia(*args, **kwargs):  # noqa: ANN002, ANN003, ANN202
        vistas.append("hash")
        return original_hash(*args, **kwargs)

    monkeypatch.setattr(builtins, "open", open_espia)
    monkeypatch.setattr(io, "open", io_open_espia)
    monkeypatch.setattr(Path, "open", path_open_espia)
    monkeypatch.setattr(manifests_mod, "sha256_file", hash_espia)
    return vistas


@pytest.fixture
def aberturas(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Registra cada ``zipfile.ZipFile`` aberto em modo de leitura."""
    abertos: list[str] = []
    original = zipfile.ZipFile

    def espia(file, mode="r", *args, **kwargs):  # noqa: ANN001, ANN002, ANN003
        if mode == "r":
            abertos.append(Path(file).name)
        return original(file, mode, *args, **kwargs)

    monkeypatch.setattr(zipfile, "ZipFile", espia)
    return abertos


@pytest.fixture
def decodificados(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Registra cada membro lido (descomprimido) de um ZIP: ``<zip>:<membro>``.

    Abrir o ZIP so para ler o diretorio central (``namelist``) nao conta aqui;
    conta em ``aberturas``.
    """
    lidos: list[str] = []
    original = _ZipFile.read

    def espia(self, name, pwd=None):  # noqa: ANN001, ANN202
        lidos.append(f"{Path(str(self.filename)).name}:{name}")
        return original(self, name, pwd)

    monkeypatch.setattr(_ZipFile, "read", espia)
    return lidos


# Tabelas fictícias dos testes (``tb_x``...): têm um contrato sintético com as colunas
# ``co_a``, ``co_b``, ``co_c`` e ``nu_b`` (todas texto), para os testes dos mecanismos
# do conversor (pulo, grupos, preservação) não dependerem do layout das tabelas reais.
TABELAS_FICTICIAS = frozenset(
    {"tb_x", "tb_y", "tb_z", "tb_b", "tb_ok", "tb_sem", "tb_vazia", "rl_x"}
)
_CONTRATO_FICTICIO = """
[dataset]
id = "{tabela}"
contract_version = 2
colunas_extras = "erro"
max_invalid_frac = 0.0

[[coluna]]
nome = "competencia"
nome_na_fonte = ["competencia"]
tipo = "date"
formato = "aaaamm"
obrigatoria = true
descricao = "Competência do ZIP."

[[coluna]]
nome = "versao"
nome_na_fonte = ["versao"]
tipo = "int64"
obrigatoria = true
descricao = "Versão do ZIP."
"""


@pytest.fixture(autouse=True)
def contratos_ficticios(monkeypatch: pytest.MonkeyPatch) -> None:
    """Contrato sintético para as tabelas fictícias; as reais usam o empacotado."""
    from quantilica.analytics.schema import DataContract

    import sigtap_fetcher.lake as lake_mod

    original = lake_mod.contrato
    feitos: dict[str, DataContract] = {}

    def contrato(tabela: str) -> DataContract:
        if tabela not in TABELAS_FICTICIAS:
            return original(tabela)
        if tabela not in feitos:
            colunas = "".join(
                f"""
[[coluna]]
nome = "{nome}"
nome_na_fonte = ["{nome.upper()}"]
tipo = "string"
descricao = "Coluna sintética."
"""
                for nome in ("co_a", "co_b", "co_c", "nu_b")
            )
            feitos[tabela] = DataContract.from_toml(
                _CONTRATO_FICTICIO.format(tabela=tabela) + colunas
            )
        return feitos[tabela]

    monkeypatch.setattr(lake_mod, "contrato", contrato)
