"""Documentação dos dados conforme a norma (normas/documentacao-dados no site)."""

from pathlib import Path

from quantilica.core import docs

from sigtap_fetcher.constants import NAO_DECLARADAS
from sigtap_fetcher.lake import converter

# As tabelas que o conversor grava mais as que o ZIP traz e o conversor nao declara
# (vazias na fonte): estas ficam `so-bruto`, com pagina e sem esquema.
DATASETS = [*converter.datasets(), *sorted(NAO_DECLARADAS)]


def test_documentacao_dos_dados() -> None:
    docs.assert_fetcher_docs(
        Path(__file__).parents[1] / "docs", DATASETS, converter.source_id
    )
