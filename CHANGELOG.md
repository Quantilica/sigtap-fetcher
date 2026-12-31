# Changelog

Todas as alterações notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/),
e este projeto adere ao [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [Não lançado]

### Alterado

- **O que era cópia local passa a vir do `quantilica-core` e do `quantilica-analytics` (kit do fetcher).** `cli.py` usa `load_host_app`/`standalone_main`; o `convert` do plugin vem de `lazy_lake_convert`; `contrato()` e a mensagem de erro em uma linha usam `load_packaged_contract` e `one_line` do `quantilica-analytics`. Os testes de molde (identidade, CLI autônoma, `convert` sem o extra e documentação) viram uma classe de `quantilica.core.testing`; o que é próprio da fonte continua nos testes daqui. Nada muda na saída dos comandos; a CLI autônoma deixa de alterar `sys.argv` (no Windows, com `quantilica-core` até a 0.44.0, ela também deixa de expandir `~`, variáveis de ambiente e curingas nos argumentos). Os pisos sobem para `quantilica-core>=0.40.0` e `quantilica-analytics>=0.25.0`.

### Removido

- **`SigtapClient.download_file`**, sem chamador: o download é feito pelo `FetcherApp` com o cliente FTP do `quantilica-core`. **Quebra a API pública** para quem o chamava de fora do pacote.
- Módulo interno `sigtap_fetcher._catalog_base`, que nada importava (o catálogo está em `catalog.py`).

## [0.10.0] - 2026-12-29

### Alterado
- **BREAKING (para quem lê o lake): `cid_principal` de `rl_procedimento_cid` passa a `pode_ser_principal`.** A coluna é um indicador sim/não (`bool`, vindo de `ST_PRINCIPAL`: o CID pode ser o principal na solicitação do procedimento), não o código do CID, que está em `codigo_cid`; outras fontes do lake usam `cid_principal` para o código do CID principal, em texto. O tipo, os valores e o nome no layout do ZIP não mudam. `contract_version` sobe a 3, o que reconverte todos os arquivos de `rl_procedimento_cid` no próximo build; um lake gerado antes precisa ser reconstruído nesse dataset, e consultas que citam `cid_principal` nele passam a citar `pode_ser_principal`. As demais tabelas não mudam.

## [0.9.0] - 2026-12-28

### Adicionado

- **Contrato de colunas** (`src/sigtap_fetcher/contratos/<tabela>.columns.toml`, 40 arquivos empacotados com o fetcher e lidos por `sigtap_fetcher.lake.contrato()`): nomes descritivos, nome no layout do ZIP, tipo, formato, descrição e unidade de cada coluna das 40 tabelas. A tabela Variáveis de cada página em `docs/datasets/` passa a derivar deles.
- `lake`: mensagens de erro de conversão com todas as linhas do erro do motor (coluna, contagem e exemplos), em vez de só a primeira; tabela do ZIP sem contrato é erro dela, não de todas.

### Alterado

- **BREAKING (para quem lê o lake): o Parquet passa a ser tipado pelo contrato** (`contract_version` 2, `quantilica.schema_version` 2). Os nomes de coluna e os tipos mudam; um lake gerado por versões anteriores precisa ser reconstruído (`convert --force` não basta: misturaria colunas antigas e novas).
  - Nomes (os de `competencia` e `versao` não mudam): `co_cid` → `codigo_cid`, `co_classificacao` → `codigo_classificacao`, `co_componente_rede` → `codigo_componente_rede`, `co_detalhe` → `codigo_detalhe`, `co_financiamento` → `codigo_financiamento`, `co_forma_organizacao` → `codigo_forma_organizacao`, `co_grupo` → `codigo_grupo`, `co_habilitacao` → `codigo_habilitacao`, `co_modalidade` → `codigo_modalidade`, `co_ocupacao` → `codigo_ocupacao`, `co_procedimento` → `codigo_procedimento`, `co_procedimento_compativel` → `codigo_procedimento_compativel`, `co_procedimento_origem` → `codigo_procedimento_origem`, `co_procedimento_principal` → `codigo_procedimento_principal`, `co_procedimento_restricao` → `codigo_procedimento_restricao`, `co_procedimento_sia_sih` → `codigo_procedimento_sia_sih`, `co_rede_atencao` → `codigo_rede_atencao`, `co_registro` → `codigo_registro`, `co_registro_compativel` → `codigo_registro_compativel`, `co_registro_principal` → `codigo_registro_principal`, `co_regra_condicionada` → `codigo_regra_condicionada`, `co_renases` → `codigo_renases`, `co_rubrica` → `codigo_rubrica`, `co_servico` → `codigo_servico`, `co_sub_grupo` → `codigo_sub_grupo`, `co_tipo_leito` → `codigo_tipo_leito`, `co_tuss` → `codigo_tuss`, `ds_detalhe` → `descricao_detalhe`, `ds_grupo_habilitacao` → `descricao_grupo_habilitacao`, `ds_procedimento` → `descricao_procedimento`, `ds_regra_condicionada` → `descricao_regra_condicionada`, `dt_competencia` → `data_competencia`, `no_cid` → `nome_cid`, `no_classificacao` → `nome_classificacao`, `no_componente_rede` → `nome_componente_rede`, `no_detalhe` → `nome_detalhe`, `no_financiamento` → `nome_financiamento`, `no_forma_organizacao` → `nome_forma_organizacao`, `no_grupo` → `nome_grupo`, `no_grupo_habilitacao` → `nome_grupo_habilitacao`, `no_habilitacao` → `nome_habilitacao`, `no_modalidade` → `nome_modalidade`, `no_ocupacao` → `nome_ocupacao`, `no_procedimento` → `nome_procedimento`, `no_procedimento_sia_sih` → `nome_procedimento_sia_sih`, `no_rede_atencao` → `nome_rede_atencao`, `no_registro` → `nome_registro`, `no_regra_condicionada` → `nome_regra_condicionada`, `no_renases` → `nome_renases`, `no_rubrica` → `nome_rubrica`, `no_servico` → `nome_servico`, `no_sub_grupo` → `nome_sub_grupo`, `no_tipo_leito` → `nome_tipo_leito`, `no_tuss` → `nome_tuss`, `nu_grupo_habilitacao` → `codigo_grupo_habilitacao`, `qt_dias_permanencia` → `quantidade_dias_permanencia`, `qt_maxima_execucao` → `quantidade_maxima_execucao`, `qt_permitida` → `quantidade_permitida`, `qt_pontos` → `quantidade_pontos`, `qt_tempo_permanencia` → `quantidade_tempo_permanencia`, `st_principal` → `cid_principal`, `tp_agravo` → `tipo_agravo`, `tp_compatibilidade` → `tipo_compatibilidade`, `tp_complexidade` → `tipo_complexidade`, `tp_estadio` → `estadiavel`, `tp_procedimento` → `tipo_procedimento`, `tp_sexo` → `sexo`, `vl_campos_irradiados` → `quantidade_campos_irradiados`, `vl_idade_maxima` → `idade_maxima_meses`, `vl_idade_minima` → `idade_minima_meses`, `vl_percentual_sa` → `percentual_servico_ambulatorial`, `vl_percentual_sh` → `percentual_servico_hospitalar`, `vl_percentual_sp` → `percentual_servico_profissional`, `vl_sa` → `valor_servico_ambulatorial`, `vl_sh` → `valor_servico_hospitalar`, `vl_sp` → `valor_servico_profissional`.
  - `competencia` passa de texto `AAAAMM` a `date` (o primeiro dia do mês do ZIP) e `data_competencia` (antes `dt_competencia`, texto), a `date`.
  - Os valores em reais passam de `double` a `decimal(14,2)` exato (`valor_servico_hospitalar`, `valor_servico_ambulatorial`, `valor_servico_profissional`); os percentuais de incremento continuam `float64` (`percentual_servico_*`); as contagens e as idades (`quantidade_*`, `idade_minima_meses`, `idade_maxima_meses`) passam de `int64` a `int32`; `cid_principal` e `estadiavel` passam de texto `S`/`N` a lógicas. `versao` segue `int64`; os códigos seguem texto.
  - **A coluna de membro `mes` (texto `MM`) deixa de existir**: o mês está em `competencia`. Ela era texto por construção, o glossário pede `mes` como `int32` e o `docs check` não aceita coluna fora do contrato. O perfil mensal do lake (`profile_from_lake`) não depende dela: cada membro do arquivo do ano registra o mês em `quantilica.members` (`period`, `AAAA-MM`; `GroupMember(period=...)` do `quantilica-analytics`), sem acrescentar coluna ao Parquet, e o perfil continua mensal (linhas e nulos por competência). Arquivo gravado antes disso é regravado uma vez, sem que os ZIPs em dia deixem de ser pulados depois.
- **Mais rigor.** Uma coluna do layout fora do contrato, ou um valor que não converte (letra no lugar de dígito, flag que não é `S`/`N`, mais de 2 casas em valor monetário), faz a conversão da competência falhar com a coluna e exemplos; antes virava nulo em silêncio (valores) ou coluna nova (nomes).
- O conversor deixa de decidir o tipo pelo layout (`_effective_kind`, `_frame_schema`, `_DTYPES`): entrega texto, com o ponto decimal posto nas colunas de escala implícita (`valor_*`, `percentual_*`), e o contrato tipa. O esquema do arquivo do ano não depende mais da união dos layouts dos membros (`_schema`): todo membro sai com as colunas do contrato, e a que o layout dele não traz fica nula (listada em `missing_columns` do rodapé).
- `CONTRACT_VERSION` do módulo `lake` sai: a versão do contrato real faz o papel e reconverte o lake sozinha.
- O extra `analysis` passa a depender de um `quantilica-analytics` (e de um `quantilica-core`) com contrato de colunas tipado (`DataContract.from_toml`, `SCHEMA_VERSION`): os pisos são `quantilica-analytics>=0.24.0` (era 0.16.0) e `quantilica-core>=0.38.0` (era 0.24.0).
- O índice próprio do pacote passa a vir antes do PyPI na resolução do `uv`: o que o índice hospeda vem só dele (um homônimo registrado no PyPI não é escolhido) e o que ele não hospeda cai no PyPI.
- Publicação: a tag precisa ser a versão do `pyproject.toml` e a suíte (matriz completa, `pyright` bloqueante) tem de passar antes de compilar e publicar.
- CI: o push e o PR rodam Python 3.12 e 3.14 (a matriz completa, com o 3.13, fica na tag e no agendamento); o `ruff` ganha teto de complexidade (o código que já passava do limite fica listado e a lista só diminui); os hooks de `pre-commit` e `pre-push` usam o `ruff` já instalado, sem `uv run`.
- README e `docs/README.md` descrevem o Parquet tipado e o contrato de colunas.

### Corrigido

- `lake`: a conversão de um ano com competências de layouts diferentes volta a funcionar com o `quantilica-analytics` 0.24.0. A coluna do contrato que o layout de uma competência não traz deixou de ser gravada como nula no membro (consta em `quantilica.missing_columns`), e o arquivo do ano, que tem um esquema só, passou a recusar o grupo ("declare it in `schema`"). O conversor declara o esquema do contrato ao gravar o grupo: a coluna ausente fica nula nas linhas da competência, como antes. Os `null_counts` por membro passam a listar só as colunas que o layout dele trouxe.

## [0.8.4] - 2026-12-15

### Corrigido

- `lake`: o conversor passa a declarar `inventory()`. A SIGTAP republica competências já publicadas (versões `_v` novas do mesmo `AAAAMM`) e o bruto guarda todas, mas o conversor grava um Parquet por competência, só da versão mais recente; sem inventário, a auditoria de cobertura cobrava Parquet das versões anteriores (`sem_parquet`). Agora as versões anteriores da mesma competência saem como `superado`, escolhidas pela mesma função do `convert` (maior sufixo `_v`; no empate, o maior carimbo `@`), e só o ZIP vencedor espera Parquet. Arquivos que não são ZIP saem como `nao_tabular` e os `.manifest.json` ficam de fora. O conversor não muda: nenhum dataset precisa de reconversão.

## [0.8.3] - 2026-12-15

### Corrigido

- Piso do grupo `dev`: `quantilica-core[docs]>=0.35.0`; o teste do perfil do lake depende do período mensal que o core passou a reconhecer.

### Alterado

- `lake`: a escolha do layout emprestado de outra competência (ZIP sem `<tabela>_layout.txt`) fica explícita: ordena pela competência (`AAAAMM`) — a mais próxima, com a anterior no empate — e não pelo sufixo `_v` do nome do arquivo. O comportamento gravado é o mesmo de antes; um teste novo cobre o caso em que o sufixo de versão e a competência discordam. Nenhum dataset precisa de reconversão.
- Documentação dos dados: `rl_procedimento_tuss` reconferida no bruto (227 competências; 238 ZIPs, contando versões regeradas; o membro existe em 148 arquivos e tem zero bytes em todos). A fonte publica a tabela vazia, então o dataset segue só no bruto, sem Parquet. Nenhum dataset precisa de reconversão.

## [0.8.2] - 2026-12-09

### Alterado

- `rl_procedimento_tuss` deixa de constar de `datasets()` (40 tabelas declaradas): a fonte a publica com zero bytes em todas as competências e o conversor nunca gravava Parquet para ela. Se um ZIP vier com linhas nessa tabela, a conversão acusa erro (citando o ZIP e dizendo que o dataset não está declarado) em vez de gravá-la sem documentação. A página dela segue `so-bruto` e diz o motivo; o teste de documentação a inclui à parte.

## [0.8.1] - 2026-12-08

### Alterado

- A publicação do wheel passa a gerar atestação de build (proveniência SLSA) e a anexar o arquivo de metadados do pacote (PEP 658) à release.

## [0.8.0] - 2026-12-06

### Adicionado

- As entradas do catálogo passam a trazer `source_modified` (a data do `LIST` do FTP, precisão de dia) e `modified_source="list"`. Um `quantilica-cli` que repassa os metadados da origem as grava no `source_meta` do sidecar quando o servidor não responde `MDTM` (o `MDTM` vence). É só metadado: não muda o frescor nem o nome do arquivo (`remote_date` segue igual). Um `quantilica-cli` mais antigo ignora as chaves.

### Alterado

- Piso de `quantilica-core` na dependência base sobe de 0.19.0 para 0.24.0, o mesmo do extra `docs`.

## [0.7.1] - 2026-12-01

### Alterado

- `lake`: a conversão abre uma só conexão DuckDB por tabela (`LakeWriter.session()`, do `quantilica-analytics` 0.16.0), usada por todos os anos da tabela, em vez de uma conexão por arquivo de ano. O resultado gravado é o mesmo. A sessão se fecha ao fim da conversão. O mínimo do `quantilica-analytics` passa a 0.16.0.

## [0.7.0] - 2026-11-28

### Corrigido

- `lake`: o conversor deixa de apagar, por padrão, o que não tem ZIP visível no bruto. O bruto é um acervo que não apaga versão, então a ausência costuma ser montagem parcial ou lenta, e o conversor não tem como distingui-la de uma retirada da fonte. Vale para o arquivo de um ano sem nenhum ZIP no bruto e para a competência que some de um ano ainda visível (ela é mantida no arquivo do ano como membro preservado, sem duplicar). Um WARNING lista o que foi mantido (`<tabela>/ano=AAAA`; `AAAAMM`). A competência cujo mês tem outro ZIP no bruto (outra versão ou carimbo) segue sendo substituída. Para remover o que não tem mais ZIP, a opção explícita é a variável de ambiente `SIGTAP_LAKE_PRUNE=1` (documentada no README). Com ZIP de nome fora do padrão no bruto nada é removido, nem com a opção, e o aviso diz isso em vez de mandar rodar com a opção. Continua valendo que nada é apagado sem ZIP algum no bruto. Enquanto houver competência ou ano mantido, a auditoria do lake reprova a publicação (`origem_sem_bruto`): numa retirada legítima pela fonte a publicação fica travada até rodar com `SIGTAP_LAKE_PRUNE=1` (ou o ZIP voltar); os avisos e o README dizem isso. Se a competência mantida foi gravada com outro contrato de conversão, o erro do grupo diz que o mês não tem ZIP no bruto e que as saídas são devolver o ZIP ou usar a opção. Um arquivo legado com duas entradas ausentes do mesmo mês mantém só a mais recente.
- `client`: arquivo listado no FTP com o prefixo `TabelaUnificada` que não casa o padrão de nome é registrado em WARNING, com a contagem e até cinco exemplos, em vez de descartado em silêncio. Se NENHUM nome for reconhecido e houver nomes com esse prefixo, a listagem levanta `FetchError` (saída diferente de 0) em vez de devolver catálogo vazio. Outros ZIPs da pasta (como o mapeamento TUSS) não contam.

## [0.6.0] - 2026-11-19

### Alterado

- **Quebra de layout no lake: um Parquet por tabela e por ano.** Antes, cada tabela tinha um Parquet por competência (`sigtap/<tabela>/ano=AAAA/mes=MM/TabelaUnificada_AAAAMM.parquet`, 8.378 arquivos de cerca de 28 KB). Agora há um por tabela e ano, com as linhas de todas as competências do ano:
  - antes: `ano=2026/mes=10/TabelaUnificada_202610.parquet`;
  - depois: `ano=2026/tb_grupo.parquet`.
  - A partição passa a ser só `ano` (inteiro). `mes` (texto de 2 dígitos) deixa de ser pasta e vira coluna do arquivo, ao lado de `competencia` (AAAAMM, como antes) e de `_origem` (chave do ZIP de origem da linha); `WHERE competencia = '202610'` e `WHERE ano = 2026 AND mes = '10'` continuam valendo. A ordem das linhas dentro do arquivo não é garantida: filtre por `mes` ou `competencia`.
  - Cada competência é um membro do grupo do ano (`LakeWriter.write_group`): competência nova, ou ZIP regerado com outro hash, reescreve só o arquivo do ano dela, e a que está em dia não é decodificada. Na conversão de uma tabela que o ZIP traz, o ZIP em dia nem é aberto; um build sem `datasets`, ou de uma tabela ausente em alguns anos, ainda lê o diretório central dos ZIPs desses anos (só a lista de membros, nada é descomprimido).
  - Tabela ausente de um ZIP, ou vazia nele, num ano em que a tabela tem dados, entra no arquivo como membro de 0 linhas: o ZIP fica em dia e deixa de ser lido a cada build. Num ano sem dado da tabela em nenhum ZIP não há arquivo; ali só se lê a lista de membros do ZIP (diretório central), sem descompactar nada.
  - ZIP que sai do bruto sai do arquivo do ano, e o arquivo de um ano sem nenhum ZIP de origem no bruto é apagado (nada é apagado se o bruto não tem ZIP algum, se há ZIP com nome fora do padrão, nem num ano em que algum ZIP falhou). Competência regerada sem a tabela perde as linhas antigas dela.
  - Uma competência que passa a falhar (ZIP ilegível, tabela sem layout) mantém no arquivo as linhas que já tinha (da mesma chave ou da mesma competência numa versão anterior), sem duplicar, e o erro continua em `ConvertResult.errors` a cada build; vale também com `force` e quando o ZIP não pode nem ser lido para calcular o hash. Só as linhas gravadas com outro contrato de conversão, ou sem os nulos por membro, não podem ser preservadas com exatidão: o grupo (tabela e ano) falha, com a causa, e é preciso reconverter.
  - ZIP com nome fora de `TabelaUnificada_AAAAMM[_vAAMMDDHHMM][@carimbo].zip` (uma cópia, por exemplo) não é convertido e vira erro em `ConvertResult.errors` a cada build, em vez de duplicar a competência.
  - O esquema do arquivo é a união das colunas das competências que ficam no ano (a coluna que só um membro removido trazia sai do arquivo, sem decodificar os membros mantidos, e o tipo dele não conflita mais; o layout de `tb_cid`, `tb_componente_rede` e `tb_procedimento` ganha coluna no meio de um ano): a competência que não traz a coluna a recebe nula. Coluna cujo tipo muda entre layouts do mesmo ano é erro daquele grupo (tabela e ano), sem travar os demais.
  - Cada membro do arquivo do ano registra, em `quantilica.members`, os nulos exatos de cada coluna que ele tinha (`null_counts`), para o perfil do lake continuar mensal (`granularidade: mensal`, períodos `AAAA-MM`, linhas e nulos por competência) mesmo com a partição por ano; competências sem linhas não aparecem no perfil. Arquivo gravado antes disso é regravado uma vez, sem que os ZIPs em dia deixem de ser pulados depois.
  - A conversão não apaga os Parquets do layout anterior (`ano=AAAA/mes=MM/`): quem tem um lake já convertido precisa removê-los uma vez, e regerar os esquemas de `docs/` depois da reconversão.
- Exige `quantilica-analytics>=0.15.0` no extra `analysis` (grupos que declaram as saídas de cada ZIP).
- Documentação dos dados: partição `ano`, colunas `mes` e `_origem` no dicionário das 40 tabelas convertidas e esquemas regerados.
- CI e infraestrutura alinhados ao template (fetcher-template v0.2.1).

### Corrigido

- Conversão do lake: com `datasets=[...]` e sem `force`, o ZIP cujas tabelas-alvo já estão em dia deixa de ser aberto (nem os arquivos de layout nem a lista de membros são lidos). Antes, cada tarefa por tabela abria todos os ZIPs antes de verificar o Parquet, o que em disco lento levava minutos por tabela sem nada a converter. As contagens de `converted` e `skipped` não mudam; o ZIP em que a tabela falta, o ZIP novo, `force` e a conversão sem `datasets` seguem abrindo o ZIP como antes.

## [0.5.0] - 2026-11-16
### Alterado
- **Quebra de layout no lake: a competência passa a `ano=AAAA/mes=MM/`.** Cada tabela continua com um Parquet por competência, com o mesmo conteúdo, mas a pasta muda. Antes e depois, em `sigtap/<tabela>/`:
  - antes: `competencia=202610/TabelaUnificada_202610.parquet`;
  - depois: `ano=2026/mes=10/TabelaUnificada_202610.parquet`.
  - A coluna `competencia` (AAAAMM, texto) deixa de ser a pasta e passa a ser coluna de dados, com os mesmos valores, de modo que `WHERE competencia = '202610'` continua valendo; `ano` (inteiro) e `mes` (texto de 2 dígitos) vêm das pastas. Não há o que agrupar: o número de arquivos não muda.
  - Na reconversão a pasta antiga `competencia=AAAAMM/` de cada tabela é apagada sozinha depois que a nova é publicada (só os Parquets deste dataset; qualquer outro arquivo fica e a pasta só some se esvaziar). Rodar a conversão de novo sobre um lake já migrado não reescreve nada.
  - Toda pasta `competencia=*` que sobrar ao fim de `convert` (competência fora do bruto visto, tabela sem layout, tabela vazia, ZIP com falha, ou arquivo alheio dentro dela) é listada em `ConvertResult.errors`, com o caminho e o motivo provável; nada além do que a migração substitui é apagado.
- Exige `quantilica-analytics>=0.12.0` no extra `analysis`.
- Documentação dos dados: partições `ano` e `mes`, `competencia` como coluna do conversor, esquemas com a coluna `competencia` (regerar os esquemas do lake depois da reconversão).

### Adicionado
- Testes de equivalência da partição: o conteúdo do lake (linhas, colunas e tipos, linhas ordenadas por tabela e competência) é igual ao do conversor da pasta `competencia=` (`tests/golden/lake_antes_da_particao.json`, gerado antes da mudança), mais segunda execução sem reescrita, migração da pasta antiga sem linhas duplicadas, `lake_audit` limpo e `profile_from_lake` com período mensal.
- Testes: identidade do registro conferida.
- Documentação dos dados em `docs/`, conforme a norma de documentação dos dados: página da fonte, página e esquema de referência para cada um dos 41 datasets (o esquema de `rl_procedimento_tuss` não existe porque a fonte publica a tabela vazia), com o dicionário de todas as variáveis. Um teste a verifica.

### Corrigido
- CI: o pyproject declara o PyPI antes do índice Quantilica (`[[tool.uv.index]]`), e o workflow perde `--index` e `--index-strategy`. Com a estratégia padrão `first-index`, o `uv sync` só consulta o índice para o que não está no PyPI (`quantilica-analytics`) e deixa de receber o 503 intermitente que o GitHub Pages devolve a caminhos inexistentes.

## [0.4.0] - 2026-11-14

### Adicionado
- O fetcher declara os fatos da fonte (`FetcherInfo`: id canônico, apelidos, órgão, licença, página e cadência) para o registro de fetchers da Quantilica.

### Alterado
- Requer `quantilica-core>=0.19.0` (e `quantilica-cli>=0.17.0` como host).
- `FetcherInfo.licenca` passa a declarar a licença da fonte: Sem licença declarada; dados públicos pela Lei 12.527/2011 (LAI) e Decreto 8.777/2016.

## [0.3.0] - 2026-11-05

### Corrigido
- O arquivo baixado passa a ter nome estável: o carimbo `@AAAAMMDD` é a data de publicação no servidor (sufixo `_v` do nome ou data da listagem), não mais o dia do download. Antes, cada execução gerava um nome novo e baixava de novo todas as competências já obtidas. Na primeira execução após esta mudança, as competências são baixadas uma vez com o novo nome.

### Alterado
- A listagem do catálogo passa a informar o tamanho (`remote_size`) e a data de publicação (`remote_date`) de cada competência, e o `check` preenche o tamanho remoto no plano.
- A chave do arquivo bruto no lake passa a ser montada com `composite_file_key` do `quantilica-core` (nome do arquivo e, quando houver, o membro do ZIP), sem mudar as partições.

## [0.2.2] - 2026-11-04

### Corrigido
- `lake`: ZIPs antigos (201412 a 2015xx) sem `tb_regra_condicionada_layout.txt` voltam a ser convertidos: o layout é o da mesma tabela na competência mais próxima do lote (empate: a anterior), com aviso no log e só se a largura bater com a dos dados; senão a tabela continua contada como erro. Nunca se usa o layout de outra tabela.

## [0.2.1] - 2026-11-04

### Corrigido
- `lake`: `vl_percentual_sh/sa/sp` (`rl_procedimento_incremento`) voltam a ter duas casas decimais (`2000` = 20,0 %); a 0.2.0 os lia como inteiros. Reconverter `rl_procedimento_incremento` com `--force`. `vl_idade_*` e `vl_campos_irradiados` continuam inteiros.
- Sem o extra `analysis`, o comando `convert` termina com código 1 e a instrução de instalação (`quantilica install sigtap --extra analysis`), sem traceback.

## [0.2.0] - 2026-11-04

### Corrigido
- `lake`: o `convert` mantinha duas versoes da mesma competencia (`select_current` agrupa pela chave inteira, que inclui `_v<timestamp>`); agora so a de maior `_v` entra por competencia.
- `lake`: `datasets()` devolvia 16 `CORE_TABLES` (uma, `tb_subgrupo`, nem existe: o nome real e `tb_sub_grupo`). Agora sao as 41 tabelas `tb_*`/`rl_*` do ZIP de 2026-10 (`ALL_TABLES`, sondadas no FTP; o plano falava em 42). Todas tem `<tabela>_layout.txt` e convertem sem parser novo; `rl_procedimento_tuss` vem vazia na fonte.
- `lake`: `LEIA_ME.TXT` e o `layout.txt` consolidado eram tratados como tabelas (erro / dataset-lixo); so `tb_*`/`rl_*` sao convertidas.
- `lake`: schema explicito no DataFrame (coluna vazia nas primeiras linhas virava `Null` e quebrava, p.ex. `rl_procedimento_habilitacao`).
- `lake`: so `vl_sh/vl_sa/vl_sp` sao dinheiro (centavos /100); `vl_idade_*`, `vl_campos_irradiados` e `vl_percentual_*` eram divididos por 100 por engano e agora sao inteiros. Reconverter `tb_procedimento`, `tb_cid` e `rl_procedimento_incremento` com `--force`.
- Política de frescor volta a F1 (`HEAD_OR_MANIFEST`): `REMOTE_ONLY` (F3, para fontes sem validadores) causava re-download diário de fontes com Last-Modified/ETag, porque descartava o Last-Modified e o nome do arquivo caía em `@hoje`.
- Aliases de grupo (`sync padrao` etc.): o `FetcherApp` recebia `alias -> str` e o
  SDK fazia `list("teses")`, resolvendo para `['t', 'e', 's', ...]` ("Grupo
  desconhecido: 't'"). O plugin agora passa `alias -> [grupo]`.
- `check`: o veredito casa a entrada por competência (AAAAMM) e versão (sufixo
  `v`), ignorando o carimbo `@AAAAMMDD` do nome local. Antes o carimbo de hoje
  era usado na busca e todo arquivo baixado em outro dia virava
  `download/not-present` (redownload diário). Sufixo `v` novo é versão nova
  (`download/new-version`).
- `lake`: tabela sem `<tabela>_layout.txt` no ZIP não é mais convertida com o
  layout da primeira tabela; entra em `errors` com o nome da tabela e do ZIP.
- Marcador pytest `network` registrado (fora do `pytest -q` padrão).
- `sync`/`check` do SIGTAP agora baixam de verdade: o catálogo era gerado por
  aritmética de competências com `ftp://` e nomes "lisos", que o cliente HTTP
  recusava e que não existem desde 2025 (`_v<timestamp>`). O catálogo passa a
  descobrir a listagem real do FTP e a usar a versão mais recente por
  competência, com `FtpClient` no `FetcherApp` e veredito de frescor local.
- `SigtapClient` usa `FtpClient.list_files` (não o inexistente `list_dir`) e
  repassa `source_id`/`dataset_id`/`producer` ao manifesto.

## [0.1.0] - 2026-11-01

### Adicionado
- Versão inicial do pacote `sigtap-fetcher` (`quantilica sigtap`).
- Suporte a `list`, `check`, `sync` e verificação de frescor via SDK `FetcherApp`.

- Conversor Universal Hive Parquet Lake com `DatasetSpec` em `lake.py`.

