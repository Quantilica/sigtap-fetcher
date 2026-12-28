---
dataset:
  id: rl_procedimento_cid
  fonte: sigtap
  titulo: "Procedimento × CID (SIGTAP)"
  resumo: "Liga cada procedimento aos CIDs com que ele pode ser solicitado, e indica se o CID pode ser o diagnóstico principal."
  orgao: Departamento de Informática do Sistema Único de Saúde (DATASUS), Ministério da Saúde
  pagina_oficial: http://sigtap.datasus.gov.br/
  licenca: "Sem licença declarada pela fonte; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016 (política de dados abertos)."
  periodicidade: mensal (uma tabela por competência; o DATASUS pode regerar uma competência depois de publicada)
  cobertura: {inicio: 2008-01, fim: em-curso}
  unidade: "um vínculo entre um procedimento e um CID-10"
  granularidade: {espacial: "nacional (sem recorte geográfico)", temporal: competência mensal}
  formato_bruto: "ZIP mensal com arquivos TXT de largura fixa, ISO-8859-1, sem separador, um arquivo por tabela; o layout vem em arquivos de texto no próprio ZIP"
  lake: {estado: convertido, particoes: [ano], chave: [competencia, codigo_procedimento, codigo_cid], colunas: 6}
  unidades_de_medida:
    versao: "AAMMDDHHMM (identificador da publicação, sem unidade)"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-11-15
  versao_fetcher: 0.4.0
---

# Procedimento × CID

## Resumo

Liga cada procedimento aos CIDs com que ele pode ser solicitado, e indica se o CID pode ser o diagnóstico principal.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `sigtap/rl_procedimento_cid` |
| Órgão | Departamento de Informática do Sistema Único de Saúde (DATASUS), Ministério da Saúde |
| Página oficial | http://sigtap.datasus.gov.br/ |
| Licença | Sem licença declarada pela fonte; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016 (política de dados abertos). |
| Periodicidade | mensal (uma tabela por competência; o DATASUS pode regerar uma competência depois de publicada) |
| Cobertura | 2008-01 a em-curso |
| Unidade (uma linha) | um vínculo entre um procedimento e um CID-10 |
| Granularidade | espacial: nacional (sem recorte geográfico); temporal: competência mensal |
| Formato bruto | ZIP mensal com arquivos TXT de largura fixa, ISO-8859-1, sem separador, um arquivo por tabela; o layout vem em arquivos de texto no próprio ZIP |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | `competencia`, `codigo_procedimento`, `codigo_cid` |
| Colunas | 6 |
| Unidades de medida | `versao`: AAMMDDHHMM (identificador da publicação, sem unidade) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-11-15 |
| Versão do fetcher | 0.4.0 |

## Origem e coleta

- O fetcher baixa, por FTP, o ZIP de cada competência do SIGTAP em `ftp2.datasus.gov.br`, pasta `/pub/sistemas/tup/downloads`. O nome na fonte é `TabelaUnificada_AAAAMM.zip` ou, quando o DATASUS regera a tabela, `TabelaUnificada_AAAAMM_vAAMMDDHHMM.zip`; o sufixo é a data e a hora da geração.
- No bruto, o arquivo fica em `tabelas/` com o carimbo de data da versão baixada (`TabelaUnificada_AAAAMM_vAAMMDDHHMM@AAAAMMDD.zip`).
- Este dataset vem do membro `rl_procedimento_cid.txt` do ZIP (dados, uma linha por registro, largura fixa) e do layout `rl_procedimento_cid_layout.txt`, que dá nome, tamanho e posição de cada coluna. O ZIP traz ainda o layout reunido de todas as tabelas (`layout.txt`), a planilha 'DATASUS - Tabela de Procedimentos - Lay-out.xls' (dicionário oficial) e o `LEIA_ME.TXT` (histórico das mudanças da estrutura). O fetcher guarda o ZIP inteiro; o conversor lê só os membros `tb_*.txt` e `rl_*.txt` e os layouts.
- Conferido em 2026-11-15 pelo tamanho dos membros dos 227 ZIPs publicados (2008-01 a 2026-11, uma competência por mês, sem lacunas), `rl_procedimento_cid.txt` existe e tem conteúdo em todos.

## Conteúdo

- Unidade de análise: um vínculo entre um procedimento e um CID-10.
- Linhas por competência: 49.108 em 2008-01, 82.494 em 2026-11; entre as 227 competências convertidas para esta página, de 49.108 a 82.494. Cada competência traz a tabela inteira, não só o que mudou.
- É a maior tabela de relação depois de `rl_procedimento_ocupacao`: 82.494 vínculos em 2026-11 (49.108 em 2008-01), para 2.955 procedimentos e 8.229 CIDs distintos; 81.993 vínculos aceitam o CID como principal e 501 não.

## Variáveis

As descrições seguem a planilha oficial de layout do ZIP ('DATASUS - Tabela de Procedimentos - Lay-out.xls'), conferidas contra os valores observados em 2026-11. Onde os dados diferem da planilha, isso está dito na coluna 'Unidade / códigos'.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `competencia` | `competencia` | data | Competência (mês) do ZIP de que a linha veio, como primeiro dia do mês; a fonte a escreve AAAAMM no nome do ZIP. Coluna do conversor, que não existe na tabela da fonte. | — | 2008 a 2026 |
| `versao` | `versao` | inteiro | Versão da publicação: sufixo _v do nome do ZIP, no formato AAMMDDHHMM (data e hora em que o DATASUS gerou o arquivo); 0 quando o nome do ZIP não traz sufixo (competências de 2008-01 a 2009-04). Coluna do conversor. | — | 2008 a 2026 |
| `codigo_procedimento` | `CO_PROCEDIMENTO` | texto | Código do procedimento, 10 dígitos: os seis primeiros dão grupo (2), subgrupo (2) e forma de organização (2); os quatro últimos identificam o procedimento dentro da forma de organização. | — | 2008 a 2026 |
| `codigo_cid` | `CO_CID` | texto | Código da CID-10; liga com tb_cid. | — | 2008 a 2026 |
| `pode_ser_principal` | `ST_PRINCIPAL` | lógico | Indicador sim/não: o CID pode ser o principal na solicitação do procedimento (`true`) ou só secundário (`false`). Não é o código do CID, que está em `codigo_cid`. Códigos e observações: S sim; N não. | — | 2008 a 2026 |
| `data_competencia` | `DT_COMPETENCIA` | data | Competência de validade do registro (AAAAMM). Igual à coluna competencia em todas as linhas conferidas. | — | 2008 a 2026 |

## No lake

- Dataset `sigtap/rl_procedimento_cid`, particionado por `ano` (inteiro); um arquivo Parquet por ano, `ano=AAAA/<tabela>.parquet`, com as linhas de todas as competências do ano. A competência de cada linha está em `competencia` (data do primeiro dia do mês); o Parquet não tem mais a coluna `mes`.
- O conversor lê cada linha de largura fixa com o layout do próprio ZIP, aparando espaços nas pontas; campo em branco vira nulo e texto é decodificado de ISO-8859-1 para UTF-8.
- O Parquet é tipado pelo contrato de colunas `contratos/rl_procedimento_cid.columns.toml` (versão 3): nomes, tipos, descrição e unidade de cada coluna estão nele e na tabela acima. Uma coluna do layout que o contrato não declara, ou um valor que não converte para o tipo, faz a conversão da competência falhar (a mensagem traz a coluna e exemplos); não há mais conversão silenciosa para nulo. Os valores `9999` que a fonte usa como 'não se aplica' ficam como estão.
- Linhas totalmente em branco são ignoradas. Se um ZIP traz mais de uma versão da mesma competência, só a de maior sufixo `_v` é convertida.
- As colunas `versao` (inteiro de 64 bits, o sufixo `_v` do ZIP), `competencia` (data do primeiro dia do mês do ZIP; o ano coincide com a partição `ano`) e `_origem` são acrescentadas pelo conversor.
- `data_competencia` é a coluna do arquivo, convertida para data (o primeiro dia do mês `AAAAMM`).
- **`pode_ser_principal` é um sim/não, não o código do CID:** o código está em `codigo_cid`. Até a versão 0.9.0 a coluna se chamava `cid_principal`; o nome foi trocado porque outras fontes do lake usam `cid_principal` para o código do CID principal (texto). Quem lê o lake precisa reconstruir o dataset e trocar o nome nas consultas.
- Nomes de antes do contrato (lake anterior ao contrato de colunas, até a reconstrução do lake): `dt_competencia` → `data_competencia`, `co_procedimento` → `codigo_procedimento`, `co_cid` → `codigo_cid`, `st_principal` → `pode_ser_principal`. As colunas `competencia` e `versao` mantêm o nome; `competencia` passa de texto `AAAAMM` a data e os demais tipos também mudaram, como descrito acima. A coluna de membro `mes` (texto `MM`) deixa de existir: o mês está em `competencia`.

## Cuidados de uso

- **Cada competência é uma fotografia completa, não um incremento.** Sem filtrar `competencia`, o mesmo registro aparece uma vez por competência (esta tabela soma 16.144.068 linhas nas 227 competências convertidas, contra 82.494 em 2026-11). Filtre uma competência ou compare competências explicitamente.
- Um procedimento sem vínculo aqui não tem restrição de CID: a ausência de linha não impede o registro.
- **Junte sempre pela mesma competência.** Códigos, nomes e valores mudam de uma competência para outra; unir tabelas de competências diferentes dá resultados que nunca existiram no SIGTAP.

## Exemplos

Procedimentos com mais CIDs principais permitidos na competência mais recente.

```python
import duckdb

duckdb.sql("""
    SELECT codigo_procedimento, count(*) AS cids
    FROM read_parquet('lake/sigtap/rl_procedimento_cid/**/*.parquet', hive_partitioning = true, union_by_name = true)
    WHERE competencia = DATE '2026-11-01' AND pode_ser_principal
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
