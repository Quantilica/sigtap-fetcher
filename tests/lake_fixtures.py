"""Brutos do SIGTAP e retrato do lake, para a prova de equivalência do conteúdo.

``build_raw`` copia os três ZIPs reais mínimos (200801, 201605 e 202610) e monta
mais dois sintéticos (202611, com acento Latin-1 e coluna esparsa, e 202612 com
uma tabela sem dado). ``snapshot`` descreve o lake por tabela e competência: número
de linhas, colunas com tipo e conteúdo ordenado, lendo cada Parquet direto (sem
hive). O arquivo do ano guarda várias competências; o retrato separa as linhas de
cada uma pelo mês da coluna ``competencia``.

Dois retratos de referência ficam em ``golden/``:

* ``lake_por_competencia.json``: o bruto gravado sem contrato, com um Parquet por
  tabela e competência (colunas ``co_*``, ``vl_*`` e números soltos), antes do
  conversor passar a um Parquet por tabela e ano e ao Parquet tipado; só a contagem
  de linhas por competência é usada, para provar que tipar não perde linhas;
* ``tipado.json``: o conversor atual, com o contrato de colunas. Regenere-o (depois
  de rever o diff) com ``python -m tests.lake_fixtures --escrever-golden``.
"""

from __future__ import annotations

import shutil
import zipfile
from pathlib import Path
from typing import Any

FIXTURES = Path(__file__).parent / "fixtures"
GOLDEN = Path(__file__).parent / "golden" / "tipado.json"
GOLDEN_ANTIGO = Path(__file__).parent / "golden" / "lake_por_competencia.json"

REAIS = ("200801", "201605", "202610")

_LAYOUT_GRUPO = (
    "Coluna,Tamanho,Inicio,Fim,Tipo\n"
    "CO_GRUPO,2,1,2,VARCHAR2\nNO_GRUPO,20,3,22,VARCHAR2\nDT_COMPETENCIA,6,23,28,CHAR\n"
)
_LAYOUT_VALOR = (
    "Coluna,Tamanho,Inicio,Fim,Tipo\n"
    "CO_PROCEDIMENTO,4,1,4,VARCHAR2\nVL_SH,8,5,12,NUMBER\nVL_IDADE_MINIMA,4,13,16,NUMBER\n"
)


def _zip_sintetico(path: Path, tabelas: dict[str, tuple[str, str]]) -> None:
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("LEIA_ME.TXT", "leia-me")
        for nome, (layout, dados) in tabelas.items():
            zf.writestr(f"{nome}_layout.txt", layout)
            zf.writestr(f"{nome}.txt", dados.encode("latin-1"))


def build_raw(root: Path) -> list[Path]:
    """Cria ``root/tabelas/*.zip`` e devolve os caminhos."""
    pasta = root / "tabelas"
    pasta.mkdir(parents=True, exist_ok=True)
    caminhos = []
    for comp in REAIS:
        destino = pasta / f"TabelaUnificada_{comp}@20261101.zip"
        shutil.copy2(FIXTURES / f"TabelaUnificada_{comp}.zip", destino)
        caminhos.append(destino)
    # Acento Latin-1 e coluna esparsa (DT_COMPETENCIA vazia nas primeiras linhas).
    grupos = "".join(
        f"{i:02d}{('AÇÃO ' + str(i)).ljust(20)}{'' if i < 5 else '202611'}\n"
        for i in range(1, 9)
    )
    valores = "0001" + "00001000" + "0012\n" + "0002" + "00002550" + "0024\n"
    sint1 = pasta / "TabelaUnificada_202611_v2611011000@20261102.zip"
    _zip_sintetico(
        sint1,
        {
            "tb_grupo": (_LAYOUT_GRUPO, grupos),
            "tb_procedimento": (_LAYOUT_VALOR, valores),
        },
    )
    # Dois meses depois, a mesma tabela com outra linha (outro mês, mesmo ano).
    sint2 = pasta / "TabelaUnificada_202612@20261201.zip"
    _zip_sintetico(sint2, {"tb_grupo": (_LAYOUT_GRUPO, "01CAMPO DE DEZEMBRO     \n")})
    return [*caminhos, sint1, sint2]


def snapshot(lake_dir: Path) -> dict[str, Any]:
    """Retrato do lake por tabela e competência (``AAAAMM``).

    Por competência: ``linhas``, ``colunas`` (nome e tipo, ordenadas por nome),
    ``conteudo`` (linhas ordenadas, nulo como texto vazio) e ``nao_nulas`` (colunas
    com algum valor). A coluna ``_origem``, do arquivo do ano, fica de fora.
    """
    import polars as pl

    saida: dict[str, Any] = {}
    base = lake_dir / "sigtap"
    for tabela in sorted(p.name for p in base.iterdir() if p.is_dir()):
        periodos: dict[str, Any] = {}
        for arquivo in sorted((base / tabela).rglob("*.parquet")):
            ano = int(arquivo.parent.name.split("=", 1)[1])
            df = pl.read_parquet(arquivo, hive_partitioning=False)
            df = df.with_columns(pl.col("competencia").dt.strftime("%m").alias("_mes"))
            for mes in sorted(df["_mes"].unique().to_list()):
                parte = df.filter(pl.col("_mes") == mes).drop("_mes", "_origem")
                parte = parte.select(sorted(parte.columns))
                comp = f"{ano:04d}{mes}"
                assert comp not in periodos, (tabela, comp)
                periodos[comp] = {
                    "linhas": parte.height,
                    "colunas": [[c, str(t)] for c, t in parte.schema.items()],
                    "nao_nulas": [
                        c for c in parte.columns if parte[c].null_count() < parte.height
                    ],
                    "conteudo": sorted(
                        ["" if v is None else str(v) for v in row]
                        for row in parte.rows()
                    ),
                }
        saida[tabela] = dict(sorted(periodos.items()))
    return saida


def parquets(lake_dir: Path) -> list[Path]:
    """Os Parquets do lake do SIGTAP, ordenados."""
    return sorted((lake_dir / "sigtap").rglob("*.parquet"))


def _escrever_golden() -> None:
    import json
    import tempfile

    from sigtap_fetcher.lake import converter

    with tempfile.TemporaryDirectory(prefix="sigtap-golden-") as tmp:
        raiz = Path(tmp)
        build_raw(raiz / "raw")
        res = converter.convert(raiz / "raw", raiz / "lake")
        assert not res.errors, res.errors
        retrato = snapshot(raiz / "lake")
    saida = {tabela: {"periodos": periodos} for tabela, periodos in retrato.items()}
    GOLDEN.parent.mkdir(parents=True, exist_ok=True)
    GOLDEN.write_text(
        json.dumps({"lake": saida}, ensure_ascii=False, indent=1, sort_keys=True)
        + "\n",
        encoding="utf-8",
    )
    print(f"golden escrito em {GOLDEN}")


if __name__ == "__main__":
    import sys

    if "--escrever-golden" not in sys.argv:
        raise SystemExit(__doc__)
    _escrever_golden()
