# Roteiro individual — Miguel Lima Quadros Gomes

> A3 · Time Índice — Grupo 4 · USUPORT · use junto com o roteiro geral e o `guia_vm_virtualbox.pdf`. A consulta M1 está no `consultas_demo_dbeaver.sql`.

| | |
|---|---|
| **Seu bloco** | 5 — VM, MySQL e ferramentas (8:30–11:00) · e a **VM pronta** antes de começar |
| **Critérios do barema** | 3 (SGBD, framework e ferramentas, **com justificativa**) · 7 (seu destaque: as triggers) · item 2 do edital ("MySQL ativo no VirtualBox e conexão com o Workbench/DBeaver") |
| **Você pilota** | VirtualBox · terminal da VM · DBeaver (Editar conexão e M1) |
| **Passagens** | Filipe te passa: "Agora, onde tudo isso roda: Miguel." · No fim: "Com o banco no ar, Alisson mostra o que tem dentro dele." |

## Antes da apresentação (é você quem garante o ambiente)

- **Véspera:**
  - VM recriada com a pasta `sql/` final. Rode `sudo mysql -e "SHOW COLUMNS FROM usuport.acidente LIKE 'id_%'"`: devem aparecer só `id`, `id_cidade` e `id_uop`.
  - Rode `sudo mysql -e "GRANT SHOW_ROUTINE ON *.* TO 'usuport_admin'@'%';"`. Sem isso, o DBeaver mostra **vazio** o código das procedures.
  - Ensaie com a rede do dia. Recomendado: **NAT com redirecionamento**, com o hospedeiro em 127.0.0.1:**3307** e o convidado na porta 3306. Funciona em qualquer Wi-Fi.
- **15 minutos antes:**
  - feche o Docker Desktop, que também usa a porta 3307;
  - ligue a VM, faça login e deixe o terminal aberto;
  - aumente a fonte em **Visualizar → Fator de escala virtual → 150%**.
- **Saiba de cor** o IP e a porta que o DBeaver usa (Bridge: o IP de `hostname -I`, porta 3306; NAT: 127.0.0.1, porta 3307).

## Bloco 5 — VM, MySQL e ferramentas (8:30–11:00) · critério 3 + edital item 2

1. **Tela: a janela do VirtualBox**, com a VM `usuport-db` **Em execução**.
   "O MySQL roda dentro desta máquina virtual do Oracle VirtualBox, com Ubuntu Server, como o edital exige."
2. **Tela: o terminal da VM.** Rode um comando por vez e comente o resultado:

   ```
   sudo systemctl status mysql        # active (running): o MySQL está no ar
   mysql --version                    # 8.4.x
   sudo ss -tlnp | grep 3306          # 0.0.0.0:3306: aceita conexão de fora da VM
   grep -E "bind-address|local_infile" /etc/mysql/mysql.conf.d/mysqld.cnf
   sudo mysql -e "SELECT user, host FROM mysql.user WHERE user LIKE 'usuport%';"
   ```

   - **bind-address:** "Por padrão o MySQL só aceita conexão de dentro da VM (127.0.0.1). Mudamos para 0.0.0.0."
   - **local_infile:** "Liberado para carregar o CSV com `LOAD DATA LOCAL INFILE`."
   - **Usuários:**
     - `usuport_admin`, para o DBeaver, com tudo, mas só no banco `usuport`;
     - `usuport_app`, para o app, só com SELECT, INSERT, UPDATE, DELETE e EXECUTE, sem DDL: é o **menor privilégio**;
     - o root não entra pela rede.
3. **Tela: DBeaver.** Clique com o botão direito na conexão → **Editar conexão** (F4) → mostre o **host** e a **porta**.
   - **Bridge:** "A VM tem IP próprio na rede, e o DBeaver conecta nesse IP, porta 3306."
   - **NAT:** "O VirtualBox redireciona a porta 3307 deste notebook para a 3306 da VM: é a 'porta configurada' do edital."

   Clique em **Testar conexão** → "Conectado".
4. **Ferramentas e porquês** (cerca de 40 s; o barema pede justificativa):
   - **MySQL 8:** está no edital. Aplica CHECK de verdade desde a versão 8.0.16. Tem CTE, funções de janela e `JSON_TABLE`, que usamos na carga e nas consultas.
   - **VirtualBox + Ubuntu Server:** exigência do edital. O MySQL 8 vem direto do `apt`, e a VM é leve, sem interface gráfica.
   - **DBeaver:** gratuito. Mostra tabelas, restrições, índices, triggers e o diagrama gerado pelo próprio banco.
   - **Python + Streamlit com mysql-connector, sem ORM:** sugeridos no edital. A interface sai com pouco código, e todo o SQL fica escrito à mão e parametrizado. Cláudio mostra.
   - **Docker:** só para testar, recriando o banco do zero a cada mudança antes de levar para a VM. **Git e GitHub** para versionar.

## Seu destaque técnico (critério 7) — cerca de 50 s

1. **Abra com:** "Meu destaque técnico são as **triggers** que mantêm a classificação do acidente."
2. **A regra (RN08):** "A classificação acompanha o pior estado físico das pessoas: se há óbito, é 'Com Vítimas Fatais'; se há ferido, 'Com Vítimas Feridas'; senão, 'Sem Vítimas'."
3. **Como funciona:** "Três triggers, `AFTER INSERT`, `UPDATE` e `DELETE` em `pessoa`, chamam a procedure `sp_recalcular_classificacao`. Vale para qualquer mudança: pelo app, pelo DBeaver ou por um script."
4. **Prova:** no DBeaver, selecione as **6 linhas da M1** e aperte **Alt+X**. Aparecem 3 resultados:
   - **Sem Vítimas** antes;
   - **Com Vítimas Fatais** depois do UPDATE: "a trigger reclassificou sozinha";
   - **Sem Vítimas** de novo depois do ROLLBACK: "nada ficou gravado; foi só uma demonstração".
5. **Cuidados técnicos** (fale um ou dois):
   - **Erro 1442:** uma trigger não pode alterar a tabela que a disparou. Por isso a trigger fica em `pessoa`, altera `acidente`, e não existe trigger em `acidente`.
   - As triggers são criadas **depois da carga**; senão disparariam 179 mil vezes.
   - Com o log binário ligado, criar trigger exige o privilégio SUPER. Por isso o `08_rotinas.sql` roda como root.

## Perguntas que podem cair para você

- **Como o DBeaver alcança o MySQL dentro da VM?** Pela rede da VM: em Bridge, ela tem IP próprio; em NAT, pelo redirecionamento de porta. No MySQL, `bind-address = 0.0.0.0` e o usuário criado com host `'%'`.
- **Bridge × NAT?** Em Bridge, a VM vira mais um computador na rede. Em NAT, ela fica "atrás" do notebook, e só entra o que for redirecionado (a porta do MySQL).
- **Por que `local_infile`?** O `LOAD DATA LOCAL INFILE` lê o arquivo na máquina do cliente. Por segurança, servidor e cliente precisam permitir.
- **Por que dois usuários?** Menor privilégio: o admin administra; o app só manipula dados e não consegue apagar tabelas.
- **Como o CSV entrou no banco?** Por `LOAD DATA LOCAL INFILE` numa tabela de staging, tudo como texto. Depois, `INSERT … SELECT DISTINCT` para cada tabela, aplicando as regras de limpeza.
- **Por que MySQL?** Está no edital, é o SGBD que conhecemos do curso, e a versão 8 tem CHECK, CTE e funções de janela.

## Se algo der errado

- **`status` mostra inactive:** rode `sudo systemctl start mysql`.
- **DBeaver não conecta:** confira o IP com `hostname -I`. Se o Wi-Fi bloquear a Bridge, troque para NAT (guia da VM, seção 2) e ajuste o DBeaver e o `.env`.
- **A M1 não mostrou "Com Vítimas Fatais" no meio:** você rodou com Ctrl+Enter, só uma linha. Selecione as 6 linhas e use **Alt+X**. Se o DBeaver pedir confirmação para o UPDATE, confirme: o ROLLBACK desfaz.

## Para estudar

- **Guia de arguição:** perguntas 15, 15b, 30 e 45 a 48.
- **Relatório:** página 20 (rotinas) e página 21 (infraestrutura).
- **O `guia_vm_virtualbox.pdf`** inteiro.
