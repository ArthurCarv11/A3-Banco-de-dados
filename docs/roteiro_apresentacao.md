# Roteiro da apresentação — A3

> **UNIFACS — Campus CTN, Salvador** · UC Projeto Integrador de Banco de Dados — Avaliação A3 · Professores: Sergio Spinola e Alexandre Anunciação
> **Time Índice — Grupo 4 · Cenário USUPORT** · base: sinistros nas rodovias federais registrados pela PRF em 2024

Cada integrante tem também um **roteiro individual** (pasta `roteiros_por_integrante`), com o seu bloco passo a passo, o seu destaque técnico e as perguntas que podem cair para você. Os códigos G1, A1, M1, AL1, C1 e F1 são as consultas do arquivo `consultas_demo_dbeaver.sql`. Todas foram testadas na versão final.

## 1. Como seremos avaliados

- **Tempo** (edital, item 5): de 15 a 20 min de apresentação, mais 5 a 10 min de **perguntas sorteadas**, individuais. Este roteiro dura **19 min**.
- **Ordem obrigatória** (edital, item 5):
  1. regra de negócio e DER;
  2. MySQL ativo no VirtualBox e conexão pelo DBeaver;
  3. app ao vivo, com inserção, consulta e exclusão e persistência no banco;
  4. perguntas sorteadas.
- **Duas personas na banca** (barema):
  - o **Cliente (A)** avalia os critérios 1 e 2, em linguagem humana;
  - o **Validador técnico (B)** avalia os critérios 3 a 8.

  Por isso começamos como uma conversa com um cliente e só depois entramos na parte técnica.
- **Pilares do edital ligados à apresentação:**
  - **Pilar 2:** demonstração da VM com MySQL, do DBeaver e do app CRUD.
  - **Pilar 3:** cada um explica decisões, detalha o SQL e **manuseia a solução**.
  - **Pilar 4:** os certificados Oracle Academy, que valem 10 dos 40 pontos.
- **Níveis do barema:** Insuficiente, Parcial, Satisfatório e **Pleno**, que é "completo, claro e com domínio".

### Regras de ouro

1. **Quem fala, pilota.** Cada um opera o mouse e o teclado no próprio bloco. Isso conta para o Pilar 3.
2. **Nos blocos 1 e 2, nada de jargão.** Nada de "3FN", "JOIN" ou "FK" com o cliente. A partir do bloco 3, use os nomes técnicos certos.
3. **Anuncie o seu destaque:** "Meu destaque técnico é…". O critério 7 é individual, e a frase ajuda a banca a anotar.
4. **Erro esperado é prova.** Antes de um comando marcado "DEVE FALHAR", diga "agora o banco vai recusar".
5. **Arthur controla o tempo** e avisa aos 10 e aos 17 minutos. Se atrasar, corte o que está marcado "(se der tempo)".
6. **Números para saber de cabeça:**
   - 603.215 linhas para 73.156 acidentes;
   - o ônibus: 1.540 linhas viram 74;
   - 13 tabelas;
   - 58 verificações, com 0 divergências.

## 2. Visão geral — cerca de 19 minutos

| # | Horário | Quem | Assunto | Barema / edital | Na tela |
|---|---|---|---|---|---|
| 1 | 0:00–2:00 | Arthur | O problema | crit. 1 (Cliente) | amostra do ônibus no Excel · relatório p. 3 |
| 2 | 2:00–3:30 | Arthur | Como o banco resolve | crit. 2 (Cliente) | relatório p. 3 (figura 1.4) |
| 3 | 3:30–6:00 | Guilherme | DER + destaque | crit. 4 e 7 · edital 1 | DER conceitual e lógico · DBeaver G1–G2 |
| 4 | 6:00–8:30 | Filipe | Normalização | crit. 5 | amostra · DBeaver A1–A3 |
| 5 | 8:30–11:00 | Miguel | VM, MySQL e ferramentas + destaque | crit. 3 e 7 · edital 2 | VirtualBox · terminal da VM · DBeaver M1 |
| 6 | 11:00–13:45 | Alisson | Banco no DBeaver, testes + destaque | crit. 3, 6 e 7 · edital 2 | DBeaver AL1–AL7 |
| 7 | 13:45–16:45 | Cláudio | App ao vivo + destaque | crit. 3 e 7 · edital 3 | app · DBeaver C1–C3 |
| 8 | 16:45–17:45 | Filipe | Uso gerencial + destaque | crit. 2, 3 e 7 | Painel do app · DBeaver F1 |
| 9 | 17:45–19:15 | Arthur | Destaque + GitHub e encerramento | crit. 7 e 8 | DBeaver A4 · página do repositório |
| — | depois | todos | perguntas sorteadas (5–10 min) | Pilar 3 | o que a banca pedir |

## 3. O que cada critério precisa mostrar

| Critério | O que a banca quer ver para dar "Pleno" | Onde mostramos | Quem |
|---|---|---|---|
| 1 Contextualização | cenário, problema e por que importa, em linguagem humana | bloco 1: o ônibus em 1.540 linhas, 6.160 mortes, quem usa o sistema | Arthur |
| 2 Estratégia de resolução | como o banco resolve: **dados, regras e uso** | bloco 2 (os três) e bloco 8 (respostas reais) | Arthur, Filipe |
| 3 Implementação e framework | tabelas, consultas, views e procedimentos; SGBD, framework e ferramentas **com justificativa** | blocos 5 (ferramentas e porquês), 6 (objetos no DBeaver) e 7 (app com SQL parametrizado) | Miguel, Alisson, Cláudio |
| 4 DER | entidades, atributos, relacionamentos, chaves e cardinalidades | bloco 3, apontando cada elemento no diagrama | Guilherme |
| 5 Normalização | as formas normais aplicadas e as decisões tomadas | bloco 4: 1FN → 2FN → 3FN no ônibus, mais 3 decisões | Filipe |
| 6 Testes e validação | como povoaram o banco e validaram consultas, regras e integridade | bloco 6: carga real, massa fictícia, 58 verificações e o banco recusando dado inválido ao vivo | Alisson |
| 7 Destaque individual | cada aluno explica um aspecto técnico | um destaque no fim de cada bloco (tabela abaixo) | todos |
| 8 GitHub | scripts SQL, DER, README e commits de cada integrante | bloco 9 | Arthur |

| Integrante | Destaque técnico (critério 7) | Prova ao vivo |
|---|---|---|
| Guilherme | traçado da via: associativa (1FN) com CHECK no lugar do catálogo | G1, e G2 com erro 3819 |
| Arthur | FK composta: pessoa só em veículo do mesmo acidente (no bloco 9) | A4, com erro 1452 |
| Miguel | triggers que reclassificam o acidente sozinhas | M1: Sem Vítimas → Com Vítimas Fatais → ROLLBACK |
| Alisson | listas pequenas e fixas como CHECK (fase do dia, condição) | AL5 com erro 3819; AL6, a colação |
| Cláudio | procedure de exclusão com transação e trava da PRF | exclusão no app; C2 com erro 1644 |
| Filipe | índice de cobertura | F1: EXPLAIN com "Using index" |

## 4. Preparação

### Até a véspera

| ☐ | Item | Quem |
|---|---|---|
| ☐ | As 5 partes commitadas, cada uma **na conta de quem a fez**, na ordem 1 → 5. Depois, o commit de Arthur com as mudanças finais (view das causas, acidente só com UOP, README e DERs) | todos / Arthur |
| ☐ | Repositório **acessível**: abrir o link numa aba anônima. Sem acesso no momento da apresentação, o critério 8 vale **zero** | Arthur |
| ☐ | VM recriada com a pasta `sql/` final. Conferir: `sudo mysql -e "SHOW COLUMNS FROM usuport.acidente LIKE 'id_%'"` deve mostrar só `id`, `id_cidade` e `id_uop`; e devem existir 4 views | Miguel |
| ☐ | Na VM: `sudo mysql -e "GRANT SHOW_ROUTINE ON *.* TO 'usuport_admin'@'%';"`. Sem isso, o DBeaver mostra o código das procedures **vazio** | Miguel |
| ☐ | Rede escolhida e ensaiada. Recomendado: **NAT com redirecionamento** (127.0.0.1:3307 → 3306 da VM), que funciona em qualquer Wi-Fi. Ajustar DBeaver e `.env` | Miguel / Arthur |
| ☐ | Conexão do DBeaver renomeada: hoje se chama `MySQL@192.168.6.250`, mas aponta para outro IP | Alisson |
| ☐ | Rodar a AL2 na VM: tudo "OK". Se houver acidente de teste incompleto (por exemplo, sem causa), excluir pelo app | Alisson |
| ☐ | Teste de ponta a ponta na VM: inserir e excluir um acidente pelo app | Cláudio |
| ☐ | **Um ensaio completo e cronometrado**, cada um pilotando o próprio bloco | todos |
| ☐ | Certificados Oracle Academy de todos (Pilar 4) | todos |

### 15 minutos antes

- ☐ **Docker Desktop fechado.** Ele usa a porta 3307 e briga com a VM em NAT.
- ☐ VM `usuport-db` ligada, e `sudo systemctl status mysql` mostrando *active (running)*.
- ☐ App da **pasta final** rodando, com a barra lateral verde mostrando "MySQL 8.4… em **usuport-db**":
  ```
  cd "C:\Users\arthu\Desktop\Códigos\A3 - material (fora do GitHub)\4_apoio\projeto_versao_final"
  python -m streamlit run app/app.py
  ```
- ☐ Abas no navegador: Consulta · Inserção · Exclusão · Painel · GitHub (página do repositório).
- ☐ DBeaver conectado na VM, com o `consultas_demo_dbeaver.sql` aberto (**Arquivo → Abrir arquivo**) e a fonte aumentada (Ctrl e +).
- ☐ Abertos e prontos:
  - `amostra_onibus_661121.csv` no Excel;
  - o relatório na página 3;
  - `der_conceitual.png` e `der_logico.png` (em `4_apoio\projeto_versao_final\docs`).
- ☐ Projetor em "duplicar" e zoom do navegador em 125%.

## 5. Bloco a bloco (resumo; o passo a passo completo está no roteiro de cada um)

### Bloco 1 — O problema · Arthur · 0:00–2:00 · critério 1 (Cliente)

**Na tela:** a amostra do ônibus no Excel, rolando devagar; depois, o relatório na página 3.

- **Abertura:** "Somos o Time Índice, grupo 4. O cenário do grupo é o **USUPORT**, e a base entregue à equipe é a planilha de sinistros nas rodovias federais registrados pela PRF em 2024."
- **O problema, com a amostra na tela:** "São **603.215 linhas para só 73.156 acidentes**. Isto aqui é **um** acidente: o ônibus de Teófilo Otoni (MG), em 21/12/2024, com 53 pessoas e 37 mortes. Ele ocupa **1.540 linhas**, porque a planilha repete o acidente inteiro para cada combinação de pessoa, causa e tipo de evento."
- **Na prática:**
  - responder "quais causas mais matam?" exige limpar e deduplicar tudo de novo;
  - corrigir o km de um acidente mexe em centenas de linhas, e se uma ficar de fora o acidente passa a ter dois valores;
  - há dado sujo: idade de 2.023 anos, ano de fabricação 0, "NA" escrito como texto.
- **Por que importa:** foram **6.160 mortes** em 2024. Esses dados orientam fiscalização, campanhas e a gestão das unidades da PRF.
- **Contexto que delimitamos:** um **sistema de gestão e análise de sinistros**, usado pelo analista de segurança viária, pelo gestor das unidades da PRF, pelo operador que cadastra ocorrências e pelo administrador de dados.

### Bloco 2 — Como o banco resolve · Arthur · 2:00–3:30 · critério 2 (Cliente)

**Na tela:** relatório, página 3 (a figura da visão geral).

- **Dados:** "A planilha foi reorganizada em 13 tabelas, e cada fato fica escrito uma única vez. O ônibus de 1.540 linhas vira 74 registros, e corrigir um dado é corrigir uma linha."
- **Regras:** "As regras do negócio, tiradas dos próprios dados, ficam **dentro do banco**, que recusa dado errado sozinho. Por exemplo:
  - todo acidente tem exatamente uma causa principal;
  - condutor e passageiro estão sempre num veículo, e o pedestre nunca;
  - uma pessoa só pode estar num veículo do mesmo acidente."
- **Uso:** "Em cima disso, temos 23 consultas gerenciais, um aplicativo para consultar, cadastrar e excluir acidentes e um painel. Um exemplo: na área rural morrem **11,15 pessoas a cada 100 acidentes**, contra **4,80** na urbana."
- **Confiança:** "Conferimos o banco contra a planilha em **58 verificações**, com **zero divergências**."
- **Onde roda:** "O banco está num MySQL dentro de uma máquina virtual, e o DBeaver e o aplicativo acessam pela rede."
- **Deixa:** "Agora a parte técnica. Guilherme."

### Bloco 3 — DER · Guilherme · 3:30–6:00 · critério 4 + destaque

**Na tela:** `der_conceitual.png` em tela cheia, depois `der_logico.png`, depois DBeaver (G1, G2).

1. **Entidades** (retângulos): ACIDENTE, PESSOA, VEÍCULO, UOP, DELEGACIA, SUPERINTENDÊNCIA.
2. **Atributos:**
   - **chave**, sublinhados: `id`, `pesid`, `id_veiculo`, `sigla`;
   - **compostos:** *local* (BR, km, sentido, município, UF) e *coordenadas*;
   - **multivalorados**, de borda dupla: *causas* (com "principal?"), *tipos* (com "ordem") e *traçado da via*;
   - **derivados**, tracejados e não guardados: *dia da semana* e *totais de vítimas*.
3. **Relacionamentos e cardinalidades:**
   - *envolve*: acidente 1:N veículo e acidente 1:N pessoa (a linha dupla indica participação total);
   - *ocupa*: veículo 0..1:N pessoa;
   - *atende*: UOP 0..1:N acidente;
   - *subordina*: delegacia 1:N UOP e superintendência 1:N delegacia.
4. **Regras que vieram dos dados:**
   - exatamente uma causa principal (73.156 de 73.156);
   - o mesmo tipo repetido em ordens diferentes (1.509 acidentes);
   - 6.577 pessoas sem veículo;
   - 17.192 veículos sem ninguém registrado;
   - superintendência de outra UF (926 acidentes de GO atendidos pela SPRF-DF).
5. **Lógico, em 20 s:** cada multivalorado virou uma tabela associativa; o pé de galinha marca o lado N; a linha tracejada é FK opcional; são 13 tabelas.

- **Destaque (≈ 50 s):** "Meu destaque técnico é o traçado da via: catálogo × tabela associativa." Mostre a **G1** (o acidente 661235 com Aclive e Curva em duas linhas) e a **G2** ("Ladeira" → **erro 3819**).

### Bloco 4 — Normalização · Filipe · 6:00–8:30 · critério 5

**Na tela:** a amostra no Excel, depois DBeaver (A1 a A3).

- **1FN:** o traçado "Declive;Reta" numa célula vira uma linha por valor; o km "286,5" e as coordenadas, que eram texto, viram DECIMAL.
- **2FN:** a chave da planilha era (acidente, pessoa, veículo, causa, ordem, traçado). Na amostra:
  - data, município e km dependem só do acidente e se repetem 1.540 vezes;
  - idade e sexo dependem só da pessoa;
  - o tipo depende de (acidente, ordem).

  Cada dependência parcial virou uma tabela. Mostre a **A1: 1.540 → 74**.
- **3FN:**
  - acidente → UOP → delegacia → superintendência virou 3 tabelas, e o acidente guarda só a UOP (**A2**);
  - o dia da semana (vem da data) e os mortos (vêm do estado físico) são calculados, não guardados;
  - município → UF virou a tabela `cidade`, com chave (nome, UF), porque há 36 nomes repetidos em UFs diferentes.
- **Anomalias eliminadas:**
  - de atualização: corrigir o km é mudar 1 linha;
  - de inserção: dá para cadastrar uma UOP ou uma causa sem acidente;
  - de exclusão: apagar um acidente não apaga a hierarquia.
- **Decisões conscientes:**
  1. o acidente guarda só a UOP: 112 ficam sem unidade, e 109 deles tinham só a delegacia ou a superintendência (0,15% da base), o que está registrado na validação (**A3**);
  2. a classificação foi mantida, com a coerência garantida por trigger (Miguel mostra);
  3. a pessoa guarda o acidente e o veículo, uma redundância controlada por FK composta (Arthur mostra no bloco 9).

### Bloco 5 — VM, MySQL e ferramentas · Miguel · 8:30–11:00 · critério 3 + edital 2 + destaque

**Na tela:** o VirtualBox com a VM ligada, o terminal da VM e o DBeaver.

```
sudo systemctl status mysql          # active (running)
mysql --version                      # 8.4.x
sudo ss -tlnp | grep 3306            # 0.0.0.0:3306 → aceita conexão de fora da VM
grep -E "bind-address|local_infile" /etc/mysql/mysql.conf.d/mysqld.cnf
sudo mysql -e "SELECT user, host FROM mysql.user WHERE user LIKE 'usuport%';"
```

- **Conexão pela rede:** no DBeaver, botão direito na conexão → **Editar conexão**. Mostre que o host e a porta são os da VM: é assim que o DBeaver chega ao MySQL dentro dela.
- **Usuários:**
  - `usuport_admin`, para o DBeaver;
  - `usuport_app`, para o app, só com SELECT/INSERT/UPDATE/DELETE + EXECUTE e sem DDL (menor privilégio).
- **Ferramentas e porquês:**
  - **MySQL 8:** está no edital; aplica CHECK de verdade desde a 8.0.16; tem CTE, funções de janela e JSON_TABLE.
  - **VirtualBox + Ubuntu Server:** exigência do edital; o MySQL vem direto do `apt`.
  - **DBeaver:** gratuito; mostra restrições e o diagrama do banco.
  - **Python + Streamlit + mysql-connector, sem ORM:** sugeridos no edital; o SQL é todo escrito à mão e parametrizado.
  - **Docker:** só para testar. **Git/GitHub:** controle de versão.
- **Destaque (≈ 50 s):** "Meu destaque técnico são as triggers da classificação." Rode a **M1**: selecione as 6 linhas e aperte **Alt+X**. O resultado vai de Sem Vítimas → Com Vítimas Fatais → ROLLBACK → Sem Vítimas.

### Bloco 6 — O banco no DBeaver, testes e validação · Alisson · 11:00–13:45 · critérios 3 e 6 + destaque

**Na tela:** DBeaver.

1. **Navegador:** `usuport` → Tabelas (13), Views (4) e Procedimentos (2). Em `pessoa`, mostre as abas:
   - Colunas (os comentários são a finalidade);
   - Chaves estrangeiras (a composta);
   - Índices;
   - Triggers.
2. **Diagrama:** botão direito em `usuport` → **Visualizar diagrama** (o ER gerado pelo próprio banco).
3. **AL1:** 13 tabelas, 4 views, 2 procedures, 3 triggers, 13 FKs e 23 CHECKs. O pacote `sql/` vai do 00 ao 08, e o `00_completo.sql` recria tudo em 1 a 2 minutos.
4. **Povoamento:**
   - a base real da PRF entra por uma staging e passa por 13 regras de limpeza (R0 a R12);
   - a massa fictícia vem do `05_dml_exemplos.sql` (**AL3**: o acidente 9000001, em Salvador).
5. **Validação:** a **AL2** ao vivo dá tudo "OK". No `04_validacao.sql` são 58 verificações de esperado × obtido, com o esperado medido no CSV por um script independente em Python: 0 divergências.
6. **Integridade (DEVE FALHAR):**
   - **AL4a**, duas causas principais → 1062;
   - **AL4b**, condutor sem veículo → 3819;
   - (se der tempo) AL4c, UOP inexistente → 1452;
   - (se der tempo) AL4d, apagar acidente com filhos → 1451.

- **Destaque (≈ 50 s):** "Meu destaque técnico: listas pequenas e fixas viraram CHECK." Mostre a **AL5** ("Madrugada" → 3819), a **AL6** (a colação aceitaria "pleno dia", e por isso existe a regra R12) e a **AL7**.
- **Não rode a seção A do `04_validacao.sql` ao vivo.** O acidente de teste entra na contagem e aparecem 6 linhas "DIVERGENTE". Use a AL2.

### Bloco 7 — App ao vivo · Cláudio · 13:45–16:45 · edital 3 + critério 3 + destaque

**Na tela:** o app e o DBeaver.

1. Na barra lateral, "MySQL 8.4… em **usuport-db**": o app está ligado ao banco da VM.
2. **Inserção** (começa vazia):
   - **Dados:** 31/12/2024, 18:00, BA → Salvador, BR 324 km 610, Crescente, Dupla, Urbano, Céu Claro, Anoitecer; traçado Reta.
   - **Unidade:** SPRF-BA → DEL01-BA → UOP01-DEL01-BA.
   - **Causas e evento:** principal Pista Escorregadia, outra Velocidade Incompatível; 1º evento Colisão traseira.
   - **Veículo e pessoas:** V1 Automóvel; P1 Condutor, V1, Ileso, Masculino; em "Quantas pessoas?" clique no **+** e, na P2, escolha Pedestre, Lesões Leves, Feminino. A classificação calculada muda para **"Com Vítimas Feridas"**.
   - Clique em **Gravar acidente** e anote o id.
3. O formulário é limpo e aparece "gravado com sucesso". Explique: START TRANSACTION → INSERTs com `%s` → COMMIT (código no `app/db.py`).
4. **Consulta** (seção Acidentes): digite o novo id em "Id do acidente" → **Buscar** → marque a linha → a ficha completa aparece.
5. **DBeaver C1:** o novo id aparece no banco. Essa é a prova de persistência.
6. **Exclusão:**
   - digite o seu id em "Id do acidente" e confira a pré-visualização (o que será apagado);
   - em "3. Confirme", digite o id de novo → **Excluir definitivamente**;
   - explique: o app manda um único `CALL sp_excluir_acidente(%s, %s)`;
   - na **C1**, o acidente sumiu.

- **Destaque (≈ 50 s):** "Meu destaque técnico é a procedure de exclusão." Mostre a **C2** (registro da PRF → **erro 1644**) e a **C3** (o código).

### Bloco 8 — Uso gerencial · Filipe · 16:45–17:45 · critérios 2 e 3 + destaque

**Na tela:** o Painel do app, depois DBeaver (F1).

- **Indicadores do topo:** 73.157 acidentes (73.156 da PRF + o fictício de teste) e 6.161 óbitos.
- **Q02**, o exemplo do edital (volume por categoria num intervalo de datas): "Reação tardia ou ineficiente do condutor" lidera, com 10.920 acidentes (14,9%). Mas "Transitar na contramão" tem 3,4% dos acidentes e **923 óbitos**. Mude o período para mostrar o filtro temporal.
- (se der tempo) **Q10:** rural **11,15** × urbano **4,80** óbitos por 100 acidentes.
- **Seção Vítimas:** Q21, homens são **81% dos mortos**; Q20 (Óbito): Teófilo Otoni (37) e **Gavião (BA), 07/01/2024, 23 mortes**.
- "O painel lê o mesmo `06_dql_consultas.sql` que roda no DBeaver: o SQL fica num lugar só."
- **Destaque (≈ 30 s):** "Meu destaque técnico é o índice de cobertura." Rode a **F1**: o EXPLAIN mostra `idx_pessoa_acidente_estado` e **Using index**.

### Bloco 9 — Destaque, GitHub e encerramento · Arthur · 17:45–19:15 · critérios 7 e 8

**Na tela:** DBeaver (A4), depois a página do repositório.

- **Destaque (≈ 45 s):** "Meu destaque técnico é a FK composta entre pessoa e veículo." Mostre a **A4** (**erro 1452**): o banco recusa pôr uma pessoa num veículo de outro acidente.

- **README:** role a página mostrando o problema, a solução, os dois DERs renderizados e como reproduzir.
- **Pastas:**
  - `sql/`: 01 (criação), 02 e 03 (carga), 04 (validação), 05 (DML), 06 (DQL), 07 (views), 08 (rotinas) e 00 (pacote único);
  - `docs/`: os DERs;
  - `dados/`: o CSV compactado.
- **Commits:** clique no número de commits, ou em *Insights → Contributors*. Cada integrante aparece com o próprio commit: "a versão 2 foi dividida por tema técnico, e cada um commitou a parte que explicou hoje".
- **Fecho:** "Entregamos o relatório técnico em PDF, o pacote SQL, a aplicação comentada, o repositório e os certificados Oracle Academy. Obrigado; estamos prontos para as perguntas."

## 6. Perguntas sorteadas (5–10 min)

- **Como responder, em 30 a 60 s:**
  1. a resposta numa frase;
  2. um exemplo do nosso projeto;
  3. se pedirem, mostrar no DBeaver ou no app.
- **Não sabe o número exato?** Diga onde está ("está na seção B do `04_validacao.sql`"). É melhor do que inventar.
- **A pergunta é individual:** os colegas não respondem por quem foi sorteado.
- **Todos precisam saber estas** (com o número no `guia_arguicao.pdf`):
  1. 1FN, 2FN e 3FN com exemplo nosso (9, 10, 11);
  2. multivalorados, compostos e derivados (4, 5, 6);
  3. por que o acidente guarda só a UOP (8);
  4. INNER × LEFT JOIN (34);
  5. por que as FKs são RESTRICT (24);
  6. como o banco garante uma causa principal (21);
  7. como o app fala com o banco, sem ORM e parametrizado (39, 40, 41);
  8. como o DBeaver chega na VM (45, 46);
  9. como a carga foi validada (32);
  10. o que fazem a view, a procedure e a trigger do projeto (15b, 42b, 44).

## 7. Plano B

| Falha | O que fazer |
|---|---|
| App ou DBeaver sem conexão (erro 2003) | conferir o IP com `hostname -I` na VM; se o Wi-Fi bloquear a Bridge, trocar para NAT (127.0.0.1:3307 → 3306) e ajustar o `.env` e o DBeaver (guia da VM, seção 2) |
| App com erro 1045 | a senha do `usuport_app` no `.env` não é a da VM; redefinir com `ALTER USER` na VM |
| Código da procedure vazio no DBeaver | `GRANT SHOW_ROUTINE ON *.* TO 'usuport_admin'@'%';` na VM, ou abrir o `sql/08_rotinas.sql` |
| CHECK com acento estranho ("LesÃµes") | defeito de exibição do MySQL; mostrar com `SHOW CREATE TABLE pessoa` (AL8) |
| App não sobe de jeito nenhum | fazer o CRUD pelo DBeaver com o `sql/05_dml_exemplos.sql` (INSERT, UPDATE e DELETE em transação) |
| Projetor ruim para o DER | zoom no PNG ou o diagrama do próprio DBeaver |
| GitHub sem internet | rotear a internet do celular; em último caso, rodar `git log --format="%an — %s"` na pasta do projeto |

## 8. Se atrasar, o que cortar

- **Bloco 3:** o DER lógico em 10 s.
- **Bloco 6:** a AL4c e a AL4d.
- **Bloco 8:** a Q10 e a Q21 (ficam a Q02 e a Q20).
- **Bloco 9:** o README em 10 s; os commits não podem ser cortados.

## 9. Arquivos desta pasta

`consultas_demo_dbeaver.sql` (as consultas da demonstração, testadas) · `amostra_onibus_661121.csv` (as 1.540 linhas do ônibus) · `roteiros_por_integrante/` (um roteiro para cada um) · `guia_arguicao.pdf` (perguntas prováveis) · `guia_vm_virtualbox.pdf` (montar a VM).
