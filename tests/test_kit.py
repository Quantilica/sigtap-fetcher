"""Testes-padrão do molde de fetcher (identidade, CLI autônoma, convert, docs)."""

from quantilica.core.testing import FetcherKitTests

from sigtap_fetcher.constants import NAO_DECLARADAS


class TestKit(FetcherKitTests):
    package = "sigtap_fetcher"
    source_id = "sigtap"
    # Tabelas que o ZIP traz e o conversor não declara (vazias na fonte): têm
    # página `so-bruto`, sem esquema.
    extra_doc_datasets = tuple(sorted(NAO_DECLARADAS))
