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

## Contrato de colunas

Cada uma das 40 tabelas tem um contrato de colunas, o arquivo `contratos/<tabela>.columns.toml` empacotado com o fetcher. Ele é a fonte única de nomes e tipos do Parquet: diz o nome da coluna no lake, o nome dela no layout do ZIP, o tipo, a descrição e a unidade que alimentam a documentação. O conversor o lê por `sigtap_fetcher.lake.contrato("<tabela>")` e o rodapé de cada arquivo registra `quantilica.schema_version`, a versão e o SHA-256 do contrato.

- Os códigos (procedimento, CID, CBO, registro, financiamento, rubrica...) são sempre texto, com os zeros à esquerda; os valores em reais (`valor_servico_hospitalar`, `valor_servico_ambulatorial`, `valor_servico_profissional`) são `decimal(14,2)` exatos, lidos dos centavos que a fonte grava; os percentuais de incremento são `float64`; as contagens e as idades em meses, `int32`; as datas de competência, `date`; e as marcas `S`/`N` (`pode_ser_principal`, `estadiavel`), lógicas.
- Uma coluna do layout do ZIP que o contrato não declara, ou um valor que não converte para o tipo, **faz a conversão da competência falhar**, com a coluna e exemplos na mensagem; antes, o valor que não convertia virava nulo em silêncio. Uma tabela nova no ZIP sem contrato também é erro: declare-a em `ALL_TABLES` e escreva o contrato.
- A coluna que o layout de uma era antiga não traz (por exemplo `quantidade_tempo_permanencia`, antes de 2012-09) fica nula, e o rodapé do membro lista essas colunas em `missing_columns`.
- Mudar o contrato (versão ou conteúdo) faz o próximo `convert` reconverter os arquivos, sem `--force`.

## Documentação dos dados

O que cada dataset contém, de onde vem, como chega ao lake e os cuidados de uso: [docs/README.md](docs/README.md).

## Licença

Distribuído sob licença MIT. Consulte [LICENSE](LICENSE) para mais detalhes.
