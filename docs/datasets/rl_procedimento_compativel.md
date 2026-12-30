---
dataset:
  id: rl_procedimento_compativel
  fonte: sigtap
  titulo: "Procedimento × procedimento compatível (SIGTAP)"
  resumo: "Pares de procedimentos que podem ou não ser registrados juntos (compatibilidade, incompatibilidade, concomitância), com a quantidade permitida."
  orgao: Departamento de Informática do Sistema Único de Saúde (DATASUS), Ministério da Saúde
  pagina_oficial: http://sigtap.datasus.gov.br/
  licenca: "Sem licença declarada pela fonte; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016 (política de dados abertos)."
  periodicidade: mensal (uma tabela por competência; o DATASUS pode regerar uma competência depois de publicada)
  cobertura: {inicio: 2008-01, fim: em-curso}
  unidade: "uma relação de compatibilidade entre um procedimento principal e um procedimento compatível, cada um com o seu instrumento de registro"
  granularidade: {espacial: "nacional (sem recorte geográfico)", temporal: competência mensal}
  formato_bruto: "ZIP mensal com arquivos TXT de largura fixa, ISO-8859-1, sem separador, um arquivo por tabela; o layout vem em arquivos de texto no próprio ZIP"
  lake: {estado: convertido, particoes: [ano], chave: [competencia, codigo_procedimento_principal, codigo_registro_principal, codigo_procedimento_compativel, codigo_registro_compativel, tipo_compatibilidade], colunas: 9}
  unidades_de_medida:
    quantidade_permitida: "quantidade"
    versao: "AAMMDDHHMM (identificador da publicação, sem unidade)"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-11-15
  versao_fetcher: 0.4.0
---

# Procedimento × procedimento compatível

## Resumo

Pares de procedimentos que podem ou não ser registrados juntos (compatibilidade, incompatibilidade, concomitância), com a quantidade permitida.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `sigtap/rl_procedimento_compativel` |
| Órgão | Departamento de Informática do Sistema Único de Saúde (DATASUS), Ministério da Saúde |
| Página oficial | http://sigtap.datasus.gov.br/ |
| Licença | Sem licença declarada pela fonte; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016 (política de dados abertos). |
| Periodicidade | mensal (uma tabela por competência; o DATASUS pode regerar uma competência depois de publicada) |
| Cobertura | 2008-01 a em-curso |
| Unidade (uma linha) | uma relação de compatibilidade entre um procedimento principal e um procedimento compatível, cada um com o seu instrumento de registro |
| Granularidade | espacial: nacional (sem recorte geográfico); temporal: competência mensal |
| Formato bruto | ZIP mensal com arquivos TXT de largura fixa, ISO-8859-1, sem separador, um arquivo por tabela; o layout vem em arquivos de texto no próprio ZIP |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | `competencia`, `codigo_procedimento_principal`, `codigo_registro_principal`, `codigo_procedimento_compativel`, `codigo_registro_compativel`, `tipo_compatibilidade` |
| Colunas | 9 |
| Unidades de medida | `quantidade_permitida`: quantidade; `versao`: AAMMDDHHMM (identificador da publicação, sem unidade) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-11-15 |
| Versão do fetcher | 0.4.0 |

## Origem e coleta

- O fetcher baixa, por FTP, o ZIP de cada competência do SIGTAP em `ftp2.datasus.gov.br`, pasta `/pub/sistemas/tup/downloads`. O nome na fonte é `TabelaUnificada_AAAAMM.zip` ou, quando o DATASUS regera a tabela, `TabelaUnificada_AAAAMM_vAAMMDDHHMM.zip`; o sufixo é a data e a hora da geração.
- No bruto, o arquivo fica em `tabelas/` com o carimbo de data da versão baixada (`TabelaUnificada_AAAAMM_vAAMMDDHHMM@AAAAMMDD.zip`).
- Este dataset vem do membro `rl_procedimento_compativel.txt` do ZIP (dados, uma linha por registro, largura fixa) e do layout `rl_procedimento_compativel_layout.txt`, que dá nome, tamanho e posição de cada coluna. O ZIP traz ainda o layout reunido de todas as tabelas (`layout.txt`), a planilha 'DATASUS - Tabela de Procedimentos - Lay-out.xls' (dicionário oficial) e o `LEIA_ME.TXT` (histórico das mudanças da estrutura). O fetcher guarda o ZIP inteiro; o conversor lê só os membros `tb_*.txt` e `rl_*.txt` e os layouts.
- Conferido em 2026-11-15 pelo tamanho dos membros dos 227 ZIPs publicados (2008-01 a 2026-11, uma competência por mês, sem lacunas), `rl_procedimento_compativel.txt` existe e tem conteúdo em todos.

## Conteúdo

- Unidade de análise: uma relação de compatibilidade entre um procedimento principal e um procedimento compatível, cada um com o seu instrumento de registro.
- Linhas por competência: 8.125 em 2008-01, 12.765 em 2026-11; entre as 227 competências convertidas para esta página, de 6.195 a 12.765. Cada competência traz a tabela inteira, não só o que mudou.
- Em 2026-11 são 12.765 relações entre 1.306 procedimentos principais e 1.561 compatíveis: 8.157 do tipo `1`, 1.628 do `2`, 2.435 do `3`, 425 do `4` e 120 do `5`.
- Na primeira competência (2008-01) eram 8.125 relações; o menor total é 6.195.

## Variáveis

As descrições seguem a planilha oficial de layout do ZIP ('DATASUS - Tabela de Procedimentos - Lay-out.xls'), conferidas contra os valores observados em 2026-11. Onde os dados diferem da planilha, isso está dito na coluna 'Unidade / códigos'.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `competencia` | `competencia` | data | Competência (mês) do ZIP de que a linha veio, como primeiro dia do mês; a fonte a escreve AAAAMM no nome do ZIP. Coluna do conversor, que não existe na tabela da fonte. | — | 2008 a 2026 |
| `versao` | `versao` | inteiro | Versão da publicação: sufixo _v do nome do ZIP, no formato AAMMDDHHMM (data e hora em que o DATASUS gerou o arquivo); 0 quando o nome do ZIP não traz sufixo (competências de 2008-01 a 2009-04). Coluna do conversor. | — | 2008 a 2026 |
| `codigo_procedimento_principal` | `CO_PROCEDIMENTO_PRINCIPAL` | texto | Código do procedimento base da compatibilidade. | — | 2008 a 2026 |
| `codigo_registro_principal` | `CO_REGISTRO_PRINCIPAL` | texto | Instrumento de registro do procedimento principal; liga com tb_registro. | — | 2008 a 2026 |
| `codigo_procedimento_compativel` | `CO_PROCEDIMENTO_COMPATIVEL` | texto | Código do procedimento relacionado ao principal. | — | 2008 a 2026 |
| `codigo_registro_compativel` | `CO_REGISTRO_COMPATIVEL` | texto | Instrumento de registro do procedimento compatível; liga com tb_registro. | — | 2008 a 2026 |
| `tipo_compatibilidade` | `TP_COMPATIBILIDADE` | texto | Tipo da relação entre os procedimentos. Códigos e observações: 1 compatível; 2 incompatível/excludente; 3 concomitante; 4 e 5 aparecem nos dados e não constam da planilha oficial. | — | 2008 a 2026 |
| `quantidade_permitida` | `QT_PERMITIDA` | inteiro | Quantidade máxima permitida do procedimento compatível. Códigos e observações: quantidade. | execuções | 2008 a 2026 |
| `data_competencia` | `DT_COMPETENCIA` | data | Competência de validade do registro (AAAAMM). Igual à coluna competencia em todas as linhas conferidas. | — | 2008 a 2026 |

## No lake

- Dataset `sigtap/rl_procedimento_compativel`, particionado por `ano` (inteiro); um arquivo Parquet por ano, `ano=AAAA/<tabela>.parquet`, com as linhas de todas as competências do ano. A competência de cada linha está em `competencia` (data do primeiro dia do mês); o Parquet não tem mais a coluna `mes`.
- O conversor lê cada linha de largura fixa com o layout do próprio ZIP, aparando espaços nas pontas; campo em branco vira nulo e texto é decodificado de ISO-8859-1 para UTF-8.
- O Parquet é tipado pelo contrato de colunas `contratos/rl_procedimento_compativel.columns.toml` (versão 2): nomes, tipos, descrição e unidade de cada coluna estão nele e na tabela acima. Uma coluna do layout que o contrato não declara, ou um valor que não converte para o tipo, faz a conversão da competência falhar (a mensagem traz a coluna e exemplos); não há mais conversão silenciosa para nulo. Os valores `9999` que a fonte usa como 'não se aplica' ficam como estão.
- Linhas totalmente em branco são ignoradas. Se um ZIP traz mais de uma versão da mesma competência, só a de maior sufixo `_v` é convertida.
- As colunas `versao` (inteiro de 64 bits, o sufixo `_v` do ZIP), `competencia` (data do primeiro dia do mês do ZIP; o ano coincide com a partição `ano`) e `_origem` são acrescentadas pelo conversor.
- `data_competencia` é a coluna do arquivo, convertida para data (o primeiro dia do mês `AAAAMM`).
- Nomes de antes do contrato (lake anterior ao contrato de colunas, até a reconstrução do lake): `co_procedimento_principal` → `codigo_procedimento_principal`, `co_registro_principal` → `codigo_registro_principal`, `co_procedimento_compativel` → `codigo_procedimento_compativel`, `co_registro_compativel` → `codigo_registro_compativel`, `tp_compatibilidade` → `tipo_compatibilidade`, `dt_competencia` → `data_competencia`, `qt_permitida` → `quantidade_permitida`. As colunas `competencia` e `versao` mantêm o nome; `competencia` passa de texto `AAAAMM` a data e os demais tipos também mudaram, como descrito acima. A coluna de membro `mes` (texto `MM`) deixa de existir: o mês está em `competencia`.

## Cuidados de uso

- **Cada competência é uma fotografia completa, não um incremento.** Sem filtrar `competencia`, o mesmo registro aparece uma vez por competência (esta tabela soma 2.203.035 linhas nas 227 competências convertidas, contra 12.765 em 2026-11). Filtre uma competência ou compare competências explicitamente.
- A chave só é única com `tipo_compatibilidade`: o mesmo par pode aparecer com mais de um tipo (117 pares repetidos sem o tipo, em 2025-01, 2025-02, 2025-08, 2025-09 e 2026-08 a 2026-11).
- Os tipos `4` e `5` não têm significado na planilha oficial (que só prevê `1`, `2` e `3`); use-os com cautela.
- **Junte sempre pela mesma competência.** Códigos, nomes e valores mudam de uma competência para outra; unir tabelas de competências diferentes dá resultados que nunca existiram no SIGTAP.

## Exemplos

Procedimentos com mais procedimentos compatíveis (tipo 1) na competência mais recente.

```python
import duckdb

duckdb.sql("""
    SELECT codigo_procedimento_principal, count(*) AS compativeis
    FROM read_parquet('lake/sigtap/rl_procedimento_compativel/**/*.parquet', hive_partitioning = true, union_by_name = true)
    WHERE competencia = DATE '2026-11-01' AND tipo_compatibilidade = '1'
    GROUP BY 1
    ORDER BY 2 DESC
    LIMIT 10
""").show()
```

## Referências

- SIGTAP (Sistema de Gerenciamento da Tabela de Procedimentos, Medicamentos e OPM do SUS): http://sigtap.datasus.gov.br/
- Arquivos de exportação do SIGTAP (FTP do DATASUS): ftp://ftp2.datasus.gov.br/pub/sistemas/tup/downloads/
- Dentro de cada ZIP: a planilha 'DATASUS - Tabela de Procedimentos - Lay-out.xls' e o `LEIA_ME.TXT`.
- Notas técnicas da CGSI/DATASUS sobre cada competência: ftp://ftp2.datasus.gov.br/pub/sistemas/tup/downloads/notastecnicas/
