# Roteiro individual — Cláudio Roberto Cruz Santiago Santos

> A3 · Time Índice — Grupo 4 · USUPORT · use junto com o roteiro geral. As consultas C1 a C3 estão no `consultas_demo_dbeaver.sql`.

| | |
|---|---|
| **Seu bloco** | 7 — App ao vivo (13:45–16:45) |
| **Critérios do barema** | 3 (implementação e framework do app) · 7 (seu destaque: a procedure de exclusão) · item 3 do edital ("execução em tempo real da aplicação, demonstrando inserção, consulta e exclusão de registros com persistência direta no banco") |
| **Você pilota** | o app no navegador · DBeaver (C1 a C3) |
| **Passagens** | Alisson te passa: "Agora o mesmo banco pelo aplicativo: Cláudio." · No fim: "Agora o uso do dia a dia: Filipe." |

## Antes da apresentação

- **Véspera:** faça na VM o roteiro inteiro uma vez: inserir, consultar e excluir.
- **No dia:**
  - o app tem de estar rodando da **pasta final** (`4_apoio\projeto_versao_final`), com a barra lateral **verde**;
  - deixe abertas, em abas, a Consulta, a Inserção e a Exclusão, e aperte **F5** em cada uma antes de começar;
  - no DBeaver, deixe o cursor na **C1**.
- **Veículos e pessoas:** não há tabela para editar. Você diz quantos são ("Quantos veículos?", "Quantas pessoas?") e aparece uma linha de campos para cada um (V1, V2… e P1, P2…).

## Bloco 7 — App ao vivo (13:45–16:45)

O edital pede **inserção, consulta e exclusão com persistência direta no banco**. Mostre as três, e a persistência no DBeaver.

### 1. Ligação com o banco (5 s)

Mostre a barra lateral: "MySQL 8.4… em **usuport-db** — banco usuport". "O app está ligado ao MySQL **da VM**: `usuport-db` é o nome da máquina virtual."

### 2. Inserção (cerca de 1 min 15 s)

Barra lateral → **Inserção**.

- **1. Dados do acidente** (o formulário começa vazio): Data **31/12/2024**, Horário **18:00**, UF **BA**, Município **Salvador** (só libera depois da UF), BR **324**, km **610**, Sentido **Crescente**, Tipo de pista **Dupla**, Uso do solo **Urbano**, Condição **Céu Claro**, Fase do dia **Anoitecer**. As coordenadas se preenchem sozinhas com o município.
  "Cada lista é igual ao CHECK do banco: o app só oferece valores que o banco aceita."
- **Unidade da PRF:** Superintendência → digite `SPRF-BA` e Enter; Delegacia → `DEL01-BA`; UOP → `UOP01-DEL01-BA`.
  "Superintendência e delegacia só filtram a lista; o banco grava **só a UOP**."
- **2. Causas:**
  - em **Causa principal**, digite `Pista Escorreg` e Enter;
  - em **Outras causas (opcional)**, digite `Velocidade` e Enter, e aperte Esc.
    "A principal é uma escolha só: não tem como marcar duas."
- **Eventos do acidente:** deixe "Quantos eventos?" em 1 e, em **1º evento**, digite `Colisão tras` e Enter.
  "Se fossem três eventos, apareceriam 1º, 2º e 3º, na ordem em que aconteceram."
- **Traçado da via:** escolha **Reta**.
- **3. Veículos:** deixe 1 veículo e, no **V1**, Tipo → **Automóvel** (marca e ano são opcionais).
- **Pessoas:**
  - na **P1**: Envolvido → **Condutor**, Veículo → **V1**, Estado físico → **Ileso**, Sexo → **Masculino**;
  - em **Quantas pessoas?**, clique no **+** (vai para 2);
  - na **P2**: Envolvido → **Pedestre** (o campo Veículo trava sozinho em "sem veículo"); Estado físico → **Lesões Leves**; Sexo → **Feminino**.
- **4. Conferência:** "A classificação calculada mudou para **Com Vítimas Feridas** porque entrou uma pessoa ferida. É a regra RN08, que o banco também garante por trigger, como Miguel mostrou."
- Clique em **Gravar acidente**.
- O formulário é **limpo** para um novo cadastro e aparece no topo (e num aviso no canto da tela) "Acidente **9000xxx** gravado com sucesso". **Anote o id.**
- Explique o que aconteceu no banco: "O app mandou START TRANSACTION, o INSERT do acidente com 14 parâmetros `%s`, as causas, o tipo, o traçado, o veículo, as duas pessoas e o COMMIT. Os valores vão **separados** do texto do SQL, e o driver faz o escape: isso impede SQL injection. E é tudo uma transação: se qualquer INSERT falhar, ROLLBACK e nada fica pela metade." Se pedirem o código, está na função `inserir_acidente` do `app/db.py` (relatório, seção 9.3).

### 3. Consulta (cerca de 30 s)

Barra lateral → **Consulta**.

- Na seção **Acidentes** (já vem selecionada), em **Id do acidente**, digite o id novo → **Buscar** → "1 acidente(s)".
- Clique na **caixinha da linha**, e a ficha abre:
  - a **Unidade PRF** UOP01-DEL01-BA / DEL01-BA / SPRF-BA, que vem pela hierarquia;
  - as causas com **principal Sim/Não**;
  - a sequência de tipos;
  - o veículo;
  - as pessoas, com o pedestre **sem veículo**.

### 4. Persistência no banco (15 s)

No DBeaver, rode a **C1**: o id novo aparece. "Está gravado no MySQL da VM, não só na tela."

### 5. Exclusão (cerca de 30 s)

Barra lateral → **Exclusão**.

- **1. Escolha o acidente:** a tabela mostra o seu e o **9000001**, que é a massa de teste. Digite o **seu id** no campo "Id do acidente" (não use o 9000001).
- **2. Confira:** "Acidente 9000xxx · 31/12/2024 às 18:00 · Salvador/BA". "Será apagado: 1 acidente, 2 pessoas, 1 veículo, 2 causas, 1 evento, 1 traçado. Até aqui nada foi alterado."
- **3. Confirme:** digite o id de novo → **Excluir definitivamente** → aparece "Acidente … excluído (COMMIT)" e as linhas removidas de cada tabela.
- Explique: "O app manda um **único** `CALL sp_excluir_acidente(%s, %s)`; a transação e a ordem filho → pai estão dentro da procedure. Depois ele relê o banco para provar que sumiu."
- Rode a **C1** de novo no DBeaver: o acidente sumiu.

## Seu destaque técnico (critério 7) — cerca de 50 s

1. **Abra com:** "Meu destaque técnico é a **procedure de exclusão**."
2. **Por quê:** "As FKs são RESTRICT: apagar o acidente direto dá o erro 1451. A procedure `sp_excluir_acidente` apaga na ordem filho → pai (pessoa → veículo → causas → tipos → traçados → acidente), numa transação **dentro do banco**. O app, o DBeaver ou qualquer outro programa usam a mesma regra."
3. **Como:**
   - trava a linha do acidente com `SELECT … FOR UPDATE`;
   - um `EXIT HANDLER` faz ROLLBACK e `RESIGNAL` em qualquer erro, então ou apaga tudo, ou nada;
   - com `SQL SECURITY INVOKER`, o `usuport_app` só precisa do privilégio EXECUTE.
4. **Prova:** "A regra de proteção também está no banco: um registro original da PRF só sai com confirmação." No DBeaver, rode a **C2**: **Error 1644**, "Registro original da PRF: confirme a exclusão…". Se perguntarem pelo código, rode a **C3**.

## (Se der tempo) uma regra barrada pelo próprio app

Na Inserção, ponha **Quantos veículos?** em **0**. O condutor fica sem veículo: aparece "Pessoa 1: Condutor precisa estar em um veículo", e o botão **Gravar** fica cinza. "O app avisa antes, e o banco também recusaria pelo CHECK, como Alisson mostrou."

## Perguntas que podem cair para você

- **O app usa ORM?** Não. Usa o `mysql-connector-python` com SQL escrito à mão no `app/db.py`. Todo o SQL fica no `app/db.py`, com os valores sempre como parâmetros `%s`.
- **O que é SQL parametrizado?** Os valores vão separados do texto do SQL (`%s`), e o driver faz o escape. Um filtro como `' OR 1=1 --` vira só texto: isso impede **SQL injection**.
- **Como funciona a inserção?** Numa única transação:
  1. o INSERT do acidente, que devolve o id (`lastrowid`);
  2. as causas (`executemany`);
  3. os tipos, com a posição virando a "ordem";
  4. o traçado e os veículos;
  5. as pessoas, com o rótulo V1 trocado pelo id real do veículo;
  6. o COMMIT. Qualquer erro gera ROLLBACK.
- **Por que o app não abre transação antes do CALL?** O `START TRANSACTION` de dentro da procedure faria COMMIT implícito do que estivesse aberto.
- **A exclusão é física ou lógica?** Física, que o edital aceita, e sempre feita pela procedure, numa transação.
- **Onde fica a senha do banco?** No `.env`, que não vai para o GitHub (o modelo é o `.env.example`). O app usa o `usuport_app`, sem permissão de DDL.

## Se algo der errado

- **Barra lateral vermelha:** erro 2003 é rede ou IP; erro 1045 é a senha do `.env`. Avise Miguel.
- **Botão Gravar cinza:** leia os avisos amarelos: o primeiro lista os campos que faltam preencher (ex.: "Preencha: data, horário…").
- **O app travou:** F5. Se o app não funcionar de jeito nenhum, faça o CRUD pelo DBeaver com o `sql/05_dml_exemplos.sql` (INSERT em transação, UPDATE e DELETE).

## Para estudar

- **Guia de arguição:** perguntas 39 a 44, 42b e 15 (a trigger dispara quando o app insere pessoas).
- **Relatório:** página 20 (procedure) e páginas 22 a 26 (aplicação).
- **No código, `app/db.py`:** as funções `inserir_acidente` e `excluir_acidente`.
