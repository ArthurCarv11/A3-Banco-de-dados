# Roteiro individual — Arthur Cordeiro de Carvalho Cruz

> A3 · Time Índice — Grupo 4 · USUPORT · use junto com o roteiro geral. A consulta A4 está no `consultas_demo_dbeaver.sql`.

| | |
|---|---|
| **Seus blocos** | 1 — O problema (0:00–2:00) · 2 — Como o banco resolve (2:00–3:30) · 9 — Destaque + GitHub e encerramento (17:45–19:15) · e o **controle do tempo** |
| **Critérios do barema** | 1 e 2, com o **Cliente (A)**, em linguagem humana · 8 (repositório) · 7 (seu destaque: a FK composta) |
| **Você pilota** | Excel com a amostra do ônibus · relatório PDF na página 3 · DBeaver (A4) · página do repositório no GitHub |
| **Passagens** | Você abre a apresentação. No fim do bloco 2: "Agora a parte técnica. Guilherme." · Filipe te passa o bloco 9: "Para fechar: Arthur." · No fim, você abre as perguntas |

## Antes da apresentação

- Abra o `amostra_onibus_661121.csv` no Excel e congele a primeira linha (**Exibir → Congelar painéis → Congelar linha superior**). Se tudo aparecer numa coluna só: **Dados → Texto para colunas → Delimitado → Ponto e vírgula**.
- Deixe o relatório aberto na **página 3** (tabela 1.3 e figura 1.4).
- **GitHub:**
  - confira os commits das 5 partes, **cada uma na conta de quem a fez**, e depois o seu commit final;
  - abra o link do repositório numa **aba anônima**: tem de abrir sem login. Sem acesso, o critério 8 é zero;
  - deixe abertas a página principal do repositório e a lista de commits.
- **Cronômetro:** avise o grupo aos **10 min** (Alisson deve estar começando) e aos **17 min** (Filipe deve estar no painel).

## Bloco 1 — O problema (0:00–2:00) · critério 1

Você está falando com o **cliente**. Não use "tabela", "JOIN", "3FN" nem "chave".

1. **Tela: a capa do relatório (ou nenhuma).**
   "Bom dia. Somos o Time Índice, grupo 4. O cenário do nosso grupo é o **USUPORT**, e a base entregue à equipe é a planilha de sinistros nas rodovias federais registrados pela **Polícia Rodoviária Federal** em 2024."
2. **Tela: a amostra no Excel**, rolando devagar; aperte **Ctrl+End** para mostrar o fim (linha 1.541).
   "Essa planilha tem **603.215 linhas**, mas só **73.156 acidentes**. Isto aqui é **um único acidente**: o ônibus que caiu em Teófilo Otoni, Minas Gerais, em 21 de dezembro de 2024, com 53 pessoas e 37 mortes. Ele ocupa **1.540 linhas**. Repare: a data, o local e o km se repetem em todas, porque a planilha copia o acidente inteiro para cada combinação de pessoa, causa e tipo de evento."
3. **Tela: o relatório, página 3 (tabela 1.3).**
   "Na prática:
   - para responder 'quais causas mais matam?' é preciso limpar e tirar as repetições de novo, a cada pergunta;
   - para corrigir o km desse acidente seria preciso mexer em 1.540 linhas, e se uma ficar de fora o mesmo acidente passa a ter dois km diferentes;
   - ainda há dado sujo: pessoa com 2.023 anos de idade, carro com ano de fabricação zero, 'NA' escrito como texto."

4. **Por que importa:**
   "São dados de segurança viária: **6.160 mortes** só em 2024. Eles orientam fiscalização, campanhas educativas e a gestão das unidades da PRF. Dado errado vira decisão errada."
5. **Contexto que delimitamos** (o edital pede):
   "Delimitamos o contexto como um **sistema de gestão e análise de sinistros**. Quem usa:
   - o analista de segurança viária;
   - o gestor das unidades da PRF (posto, delegacia e superintendência);
   - o operador que cadastra as ocorrências;
   - o administrador dos dados."

## Bloco 2 — Como o banco resolve (2:00–3:30) · critério 2

O barema fala em **dados, regras e uso**. Use essas três palavras.

**Tela: o relatório, página 3 (figura 1.4, a visão geral).**

1. **Dados:** "Carregamos a planilha uma vez e a reorganizamos em 13 tabelas, onde cada fato fica escrito **uma única vez**: o acidente, cada pessoa, cada veículo, cada causa. Aquele ônibus de 1.540 linhas vira 74 registros, e corrigir um dado passa a ser corrigir uma linha."
2. **Regras:** "As regras do negócio, que tiramos dos próprios dados, ficam **dentro do banco**, e ele recusa dado errado sozinho. Por exemplo:
   - todo acidente tem exatamente uma causa principal;
   - condutor e passageiro sempre estão num veículo, e pedestre nunca;
   - uma pessoa só pode estar num veículo do mesmo acidente.

   Daqui a pouco vocês vão ver o banco recusando dado inválido ao vivo."
3. **Uso:** "Em cima disso, temos 23 consultas gerenciais, um aplicativo para consultar, cadastrar e excluir acidentes e um painel. Um exemplo: na área rural morrem **11,15 pessoas a cada 100 acidentes**; na urbana, **4,80**. É mais que o dobro."
4. **Confiança:** "Conferimos o banco contra a planilha original em **58 verificações**, com **zero divergências**."
5. **Onde roda:** "O banco roda num MySQL dentro de uma máquina virtual, como o edital pede, e o aplicativo e a ferramenta de inspeção acessam pela rede."
6. **Passagem:** "Agora a parte técnica. Guilherme."

## Bloco 9 — Seu destaque + GitHub e encerramento (17:45–19:15)

### Seu destaque técnico (critério 7) — cerca de 45 s

**Tela: DBeaver, consulta A4.**

1. **Abra com:** "Meu destaque técnico é a **FK composta** entre pessoa e veículo."
2. **O problema:** "Pedestres e testemunhas não têm veículo, então a pessoa precisa guardar o `id_acidente`. Mas, para quem está num veículo, o acidente também pode ser obtido pelo veículo: é uma redundância."
3. **A decisão:** "Mantivemos as duas colunas, para simplificar as consultas, e **controlamos** a redundância. A FK `(id_veiculo, id_acidente) → veiculo(id, id_acidente)`, apoiada na UNIQUE `uq_veiculo_id_acidente`, faz o banco recusar uma pessoa num veículo de outro acidente."
4. **Prova:** "Agora vou tentar colocar uma pessoa do acidente 571774 dentro do ônibus." Rode a **A4** (Ctrl+Enter). Resultado esperado: **Error 1452**, `fk_pessoa_veiculo_mesmo_acidente`.
5. **Fecho:** "A anomalia que a 3FN quer evitar fica impossível."

### GitHub (critério 8) — cerca de 45 s

O barema pede **scripts SQL (criação e carga), DER, README e histórico de commits dos integrantes**.

1. **Tela: a página do repositório.** Role o README: o problema, a solução, os **dois DERs** renderizados e como reproduzir.
2. **Pastas:**
   - `sql/`: 01 é a **criação**; 02 e 03 são a **carga**; depois 04 (validação), 05 (DML), 06 (DQL), 07 (views), 08 (rotinas) e 00 (o pacote único);
   - `docs/`: os DERs;
   - `dados/`: o CSV compactado.
3. **Commits:** clique no número de commits, acima da lista de arquivos (ou em *Insights → Contributors*).
   "Cada integrante aparece com o próprio commit. A versão 2 foi dividida por **tema técnico**, e cada um commitou a parte que explicou hoje: Alisson os CHECKs, Guilherme o traçado, Filipe o índice, Cláudio a procedure e Miguel as triggers."
4. **Fecho:** "Entregamos o relatório técnico em PDF, o pacote SQL, a aplicação comentada, o repositório e os certificados Oracle Academy. Obrigado; estamos prontos para as perguntas."

## Perguntas que podem cair para você

- **Qual é o contexto de aplicabilidade?** Um sistema de gestão e análise de sinistros em rodovias federais. Ele troca a planilha da PRF por um banco normalizado, com consulta, cadastro, exclusão e painel.
- **Por que 603 mil linhas para 73 mil acidentes?** Cada linha é uma combinação acidente × pessoa × causa × tipo. No ônibus são 53 pessoas × 4 causas × 7 tipos = 1.484 linhas, mais 56 de dois semirreboques sem ninguém: 1.540.
- **De onde saíram as regras de negócio?** Do próprio CSV: 100% dos acidentes têm exatamente uma causa principal; pedestres nunca têm veículo; 1.509 acidentes repetem um tipo.
- **`pessoa` tem `id_acidente` e `id_veiculo`; isso fere a 3FN?** Para quem está em veículo, há redundância. Foi uma decisão consciente, controlada pela FK composta: o banco recusa a divergência (erro 1452).
- **Por que a PK de `acidente`, `pessoa` e `veiculo` é o id da PRF?** É a chave natural e estável da fonte, e dá rastreabilidade. Registros novos usam a faixa a partir de 9.000.001.

## Se algo der errado

- **Excel mostra tudo numa coluna:** **Dados → Texto para colunas → Ponto e vírgula**, ou abra no Bloco de Notas: a repetição aparece do mesmo jeito.
- **GitHub sem internet:** roteie a internet do celular. Em último caso, na pasta do projeto, rode `git log --format="%an — %s"` para mostrar os autores dos commits.
- **A A4 não deu erro:** o banco da VM não está na versão final. Avise Miguel e não insista na frente da banca.

## Para estudar

- **Guia de arguição:** perguntas 1, 2, 3, 14 e 22 (e, como as perguntas são sorteadas, a seção de normalização: 9 a 13).
- **Relatório:** páginas 3 a 6 (contexto, requisitos e regras) e 12 (decisões conscientes).
- **O README** do repositório.
