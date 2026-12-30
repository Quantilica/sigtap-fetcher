---
dataset:
  id: rl_procedimento_incremento
  fonte: sigtap
  titulo: "Procedimento × incremento por habilitação (SIGTAP)"
  resumo: "Percentuais de incremento sobre os valores hospitalar, ambulatorial e profissional que um procedimento recebe quando o estabelecimento tem uma habilitação."
  orgao: Departamento de Informática do Sistema Único de Saúde (DATASUS), Ministério da Saúde
  pagina_oficial: http://sigtap.datasus.gov.br/
  licenca: "Sem licença declarada pela fonte; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016 (política de dados abertos)."
  periodicidade: mensal (uma tabela por competência; o DATASUS pode regerar uma competência depois de publicada)
  cobertura: {inicio: 2008-01, fim: em-curso}
  unidade: "um incremento percentual de um procedimento por habilitação"
  granularidade: {espacial: "nacional (sem recorte geográfico)", temporal: competência mensal}
  formato_bruto: "ZIP mensal com arquivos TXT de largura fixa, ISO-8859-1, sem separador, um arquivo por tabela; o layout vem em arquivos de texto no próprio ZIP"
  lake: {estado: convertido, particoes: [ano], chave: [competencia, codigo_procedimento, codigo_habilitacao], colunas: 8}
  unidades_de_medida:
    percentual_servico_hospitalar: "%"
    percentual_servico_ambulatorial: "%"
    percentual_servico_profissional: "%"
    versao: "AAMMDDHHMM (identificador da publicação, sem unidade)"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-11-15
  versao_fetcher: 0.4.0
---

# Procedimento × incremento por habilitação

## Resumo

Percentuais de incremento sobre os valores hospitalar, ambulatorial e profissional que um procedimento recebe quando o estabelecimento tem uma habilitação.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `sigtap/rl_procedimento_incremento` |
| Órgão | Departamento de Informática do Sistema Único de Saúde (DATASUS), Ministério da Saúde |
| Página oficial | http://sigtap.datasus.gov.br/ |
| Licença | Sem licença declarada pela fonte; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016 (política de dados abertos). |
| Periodicidade | mensal (uma tabela por competência; o DATASUS pode regerar uma competência depois de publicada) |
| Cobertura | 2008-01 a em-curso |
| Unidade (uma linha) | um incremento percentual de um procedimento por habilitação |
| Granularidade | espacial: nacional (sem recorte geográfico); temporal: competência mensal |
| Formato bruto | ZIP mensal com arquivos TXT de largura fixa, ISO-8859-1, sem separador, um arquivo por tabela; o layout vem em arquivos de texto no próprio ZIP |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | `competencia`, `codigo_procedimento`, `codigo_habilitacao` |
| Colunas | 8 |
| Unidades de medida | `percentual_servico_hospitalar`: %; `percentual_servico_ambulatorial`: %; `percentual_servico_profissional`: %; `versao`: AAMMDDHHMM (identificador da publicação, sem unidade) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-11-15 |
| Versão do fetcher | 0.4.0 |

## Origem e coleta

- O fetcher baixa, por FTP, o ZIP de cada competência do SIGTAP em `ftp2.datasus.gov.br`, pasta `/pub/sistemas/tup/downloads`. O nome na fonte é `TabelaUnificada_AAAAMM.zip` ou, quando o DATASUS regera a tabela, `TabelaUnificada_AAAAMM_vAAMMDDHHMM.zip`; o sufixo é a data e a hora da geração.
- No bruto, o arquivo fica em `tabelas/` com o carimbo de data da versão baixada (`TabelaUnificada_AAAAMM_vAAMMDDHHMM@AAAAMMDD.zip`).
- Este dataset vem do membro `rl_procedimento_incremento.txt` do ZIP (dados, uma linha por registro, largura fixa) e do layout `rl_procedimento_incremento_layout.txt`, que dá nome, tamanho e posição de cada coluna. O ZIP traz ainda o layout reunido de todas as tabelas (`layout.txt`), a planilha 'DATASUS - Tabela de Procedimentos - Lay-out.xls' (dicionário oficial) e o `LEIA_ME.TXT` (histórico das mudanças da estrutura). O fetcher guarda o ZIP inteiro; o conversor lê só os membros `tb_*.txt` e `rl_*.txt` e os layouts.
- Conferido em 2026-11-15 pelo tamanho dos membros dos 227 ZIPs publicados (2008-01 a 2026-11, uma competência por mês, sem lacunas), `rl_procedimento_incremento.txt` existe e tem conteúdo em todos.

## Conteúdo

- Unidade de análise: um incremento percentual de um procedimento por habilitação.
- Linhas por competência: 1.440 em 2008-01, 2.710 em 2026-11; entre as 227 competências convertidas para esta página, de 1.414 a 2.710. Cada competência traz a tabela inteira, não só o que mudou.
- Em 2026-11 são 2.710 incrementos para 815 procedimentos e 74 habilitações. Os percentuais chegam a 188,63% (SH), 890% (SA) e 452,86% (SP).

## Variáveis

As descrições seguem a planilha oficial de layout do ZIP ('DATASUS - Tabela de Procedimentos - Lay-out.xls'), conferidas contra os valores observados em 2026-11. Onde os dados diferem da planilha, isso está dito na coluna 'Unidade / códigos'.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `competencia` | `competencia` | data | Competência (mês) do ZIP de que a linha veio, como primeiro dia do mês; a fonte a escreve AAAAMM no nome do ZIP. Coluna do conversor, que não existe na tabela da fonte. | — | 2008 a 2026 |
| `versao` | `versao` | inteiro | Versão da publicação: sufixo _v do nome do ZIP, no formato AAMMDDHHMM (data e hora em que o DATASUS gerou o arquivo); 0 quando o nome do ZIP não traz sufixo (competências de 2008-01 a 2009-04). Coluna do conversor. | — | 2008 a 2026 |
| `codigo_procedimento` | `CO_PROCEDIMENTO` | texto | Código do procedimento, 10 dígitos: os seis primeiros dão grupo (2), subgrupo (2) e forma de organização (2); os quatro últimos identificam o procedimento dentro da forma de organização. | — | 2008 a 2026 |
| `codigo_habilitacao` | `CO_HABILITACAO` | texto | Habilitação que dá direito ao incremento; liga com tb_habilitacao. | — | 2008 a 2026 |
| `percentual_servico_hospitalar` | `VL_PERCENTUAL_SH` | número | Percentual de incremento sobre o serviço hospitalar (SH); a fonte grava duas casas implícitas, o conversor divide por 100. Códigos e observações: % (20,0 = 20%). | % | 2008 a 2026 |
| `percentual_servico_ambulatorial` | `VL_PERCENTUAL_SA` | número | Percentual de incremento sobre o serviço ambulatorial (SA), mesma escala. Códigos e observações: % (20,0 = 20%). | % | 2008 a 2026 |
| `percentual_servico_profissional` | `VL_PERCENTUAL_SP` | número | Percentual de incremento sobre o serviço profissional (SP), mesma escala. Códigos e observações: % (20,0 = 20%). | % | 2008 a 2026 |
| `data_competencia` | `DT_COMPETENCIA` | data | Competência de validade do registro (AAAAMM). Igual à coluna competencia em todas as linhas conferidas. | — | 2008 a 2026 |

## No lake

- Dataset `sigtap/rl_procedimento_incremento`, particionado por `ano` (inteiro); um arquivo Parquet por ano, `ano=AAAA/<tabela>.parquet`, com as linhas de todas as competências do ano. A competência de cada linha está em `competencia` (data do primeiro dia do mês); o Parquet não tem mais a coluna `mes`.
- O conversor lê cada linha de largura fixa com o layout do próprio ZIP, aparando espaços nas pontas; campo em branco vira nulo e texto é decodificado de ISO-8859-1 para UTF-8.
- O Parquet é tipado pelo contrato de colunas `contratos/rl_procedimento_incremento.columns.toml` (versão 2): nomes, tipos, descrição e unidade de cada coluna estão nele e na tabela acima. Uma coluna do layout que o contrato não declara, ou um valor que não converte para o tipo, faz a conversão da competência falhar (a mensagem traz a coluna e exemplos); não há mais conversão silenciosa para nulo. Os valores `9999` que a fonte usa como 'não se aplica' ficam como estão.
- Linhas totalmente em branco são ignoradas. Se um ZIP traz mais de uma versão da mesma competência, só a de maior sufixo `_v` é convertida.
- As colunas `versao` (inteiro de 64 bits, o sufixo `_v` do ZIP), `competencia` (data do primeiro dia do mês do ZIP; o ano coincide com a partição `ano`) e `_origem` são acrescentadas pelo conversor.
- `data_competencia` é a coluna do arquivo, convertida para data (o primeiro dia do mês `AAAAMM`).
- Nomes de antes do contrato (lake anterior ao contrato de colunas, até a reconstrução do lake): `dt_competencia` → `data_competencia`, `co_procedimento` → `codigo_procedimento`, `co_habilitacao` → `codigo_habilitacao`, `vl_percentual_sh` → `percentual_servico_hospitalar`, `vl_percentual_sa` → `percentual_servico_ambulatorial`, `vl_percentual_sp` → `percentual_servico_profissional`. As colunas `competencia` e `versao` mantêm o nome; `competencia` passa de texto `AAAAMM` a data e os demais tipos também mudaram, como descrito acima. A coluna de membro `mes` (texto `MM`) deixa de existir: o mês está em `competencia`.

## Cuidados de uso

- **Cada competência é uma fotografia completa, não um incremento.** Sem filtrar `competencia`, o mesmo registro aparece uma vez por competência (esta tabela soma 471.862 linhas nas 227 competências convertidas, contra 2.710 em 2026-11). Filtre uma competência ou compare competências explicitamente.
- A fonte não declara a escala dos percentuais (o layout só informa a largura); a escala de duas casas foi deduzida da distribuição dos valores (em 2008-01 só `0`, `66,67` e `100`). Veja a nota técnica da competência se precisar de certeza.
- **Junte sempre pela mesma competência.** Códigos, nomes e valores mudam de uma competência para outra; unir tabelas de competências diferentes dá resultados que nunca existiram no SIGTAP.

## Exemplos

Maiores incrementos percentuais ambulatoriais na competência mais recente.

```python
import duckdb

duckdb.sql("""
    SELECT codigo_procedimento, codigo_habilitacao, percentual_servico_ambulatorial
    FROM read_parquet('lake/sigtap/rl_procedimento_incremento/**/*.parquet', hive_partitioning = true, union_by_name = true)
    WHERE competencia = DATE '2026-11-01'
    ORDER BY percentual_servico_ambulatorial DESC
    LIMIT 10
""").show()
```

## Referências

- SIGTAP (Sistema de Gerenciamento da Tabela de Procedimentos, Medicamentos e OPM do SUS): http://sigtap.datasus.gov.br/
- Arquivos de exportação do SIGTAP (FTP do DATASUS): ftp://ftp2.datasus.gov.br/pub/sistemas/tup/downloads/
- Dentro de cada ZIP: a planilha 'DATASUS - Tabela de Procedimentos - Lay-out.xls' e o `LEIA_ME.TXT`.
- Notas técnicas da CGSI/DATASUS sobre cada competência: ftp://ftp2.datasus.gov.br/pub/sistemas/tup/downloads/notastecnicas/
