# sigtap-fetcher

[![CI](https://github.com/Quantilica/sigtap-fetcher/actions/workflows/test.yml/badge.svg)](https://github.com/Quantilica/sigtap-fetcher/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)

Coletor e conversor Lake Hive para dados abertos de **Tabela Unificada de Procedimentos do SUS (SIGTAP)** (`sigtap`), parte do ecossistema [Quantilica](https://quantilica.com).

## Instalação

### Via CLI Quantilica (recomendado)

```bash
quantilica install sigtap
```

Para instalar com suporte à conversão Parquet Lake:

```bash
quantilica install sigtap --extra analysis
```

### Como biblioteca Python

```bash
uv add sigtap-fetcher --index https://index.quantilica.com/simple/
```

Com o extra de análise analítica:

```bash
uv add 'sigtap-fetcher[analysis]' --index https://index.quantilica.com/simple/
```

## Uso via CLI

```bash
# Listar conjuntos disponíveis
quantilica sigtap list

# Verificar novos arquivos e frescor
quantilica sigtap check

# Sincronizar arquivos para o diretório local bruto
quantilica sigtap sync -o /data/sigtap

# Converter acervo bruto para o Universal Hive Parquet Lake
quantilica sigtap convert -i /data/sigtap -o /data/lake
```

### Competência ou ano sem ZIP no bruto

O bruto é um acervo que não apaga versão; por isso, um ZIP que não está visível no bruto (montagem parcial ou fora do ar, um ano faltando) **não** apaga nada no lake. O `convert` mantém o arquivo do ano, ou a competência dentro dele, e registra um WARNING com o que foi mantido. Para remover de fato o que não tem mais ZIP de origem, rode o `convert` com a variável de ambiente `SIGTAP_LAKE_PRUNE=1`:

```bash
SIGTAP_LAKE_PRUNE=1 quantilica sigtap convert -i /data/sigtap -o /data/lake
```

Enquanto houver competência ou ano mantido sem ZIP de origem, a auditoria do lake reprova a publicação (`origem_sem_bruto`). Numa retirada legítima pela fonte, a publicação fica travada até o `convert` rodar com `SIGTAP_LAKE_PRUNE=1` (ou até o ZIP voltar ao bruto).

Um ZIP que foi substituído por outra versão da mesma competência sai do arquivo do ano sem a opção. Havendo ZIP com nome fora do padrão `TabelaUnificada_AAAAMM[_vAAMMDDHHMM][@carimbo].zip` no bruto, nada é removido, nem com a opção, até o nome ser corrigido.

## Documentação dos dados

O que cada dataset contém, de onde vem, como chega ao lake e os cuidados de uso: [docs/README.md](docs/README.md).

## Licença

Distribuído sob licença MIT. Consulte [LICENSE](LICENSE) para mais detalhes.
