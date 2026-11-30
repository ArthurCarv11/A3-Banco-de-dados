# Roteiro individual — Alisson Sousa Santos

> A3 · Time Índice — Grupo 4 · USUPORT · use junto com o roteiro geral. As consultas AL1 a AL8 estão no `consultas_demo_dbeaver.sql`.

| | |
|---|---|
| **Seu bloco** | 6 — O banco no DBeaver, testes e validação (11:00–13:45) |
| **Critérios do barema** | 3 (implementação: tabelas, consultas, views e procedimentos) · 6 (simulação, testes e validação) · 7 (seu destaque: CHECK no lugar de tabela) · item 2 do edital (inspeção no DBeaver) |
| **Você pilota** | DBeaver |
| **Passagens** | Miguel te passa: "Com o banco no ar, Alisson mostra o que tem dentro dele." · No fim: "Agora o mesmo banco pelo aplicativo: Cláudio." |

## Antes da apresentação

- **Véspera:** rode a **AL2** na VM. Tudo deve dar "OK". Se aparecer "DIVERGENTE", rode a **AL3**: pode haver um acidente de teste incompleto (sem causa, por exemplo). Peça para Cláudio excluí-lo pelo app.
- Renomeie a conexão da VM no DBeaver: botão direito → **Renomear**, por exemplo "VM usuport". Hoje o nome mostra um IP antigo.
- No dia, deixe o `consultas_demo_dbeaver.sql` aberto (**Arquivo → Abrir arquivo**), conectado na VM, com a fonte aumentada (Ctrl e +).

## Bloco 6 — O banco no DBeaver, testes e validação (11:00–13:45)

### Parte 1 — o que foi implementado (critério 3, cerca de 1 min)

1. **Navegador** (painel da esquerda): abra a conexão da VM → `usuport`.
   - **Tabelas (13):** "13 tabelas na 3FN."
   - **Views (4):** "consultas guardadas: a ficha do acidente, os totais, a pessoa com o veículo e a conferência da classificação."
   - **Procedimentos (2):** a exclusão e o recálculo da classificação.
2. **Abra a tabela `pessoa`** (duplo clique) e mostre as abas:
   - **Colunas:** "o comentário de cada coluna é a finalidade dela";
   - **Chaves estrangeiras:** a FK composta `fk_pessoa_veiculo_mesmo_acidente`;
   - **Índices:** o `idx_pessoa_acidente_estado`;
   - **Triggers** (ou Gatilhos): `trg_pessoa_ai`, `au` e `ad`.
3. Botão direito em `usuport` → **Visualizar diagrama**: "o diagrama gerado pelo **próprio banco**, a partir das FKs."
4. Rode a **AL1** (Ctrl+Enter): 13 tabelas, 4 views, 2 procedures, 3 triggers, 13 FKs e 23 CHECKs.
   "O pacote `sql/` vai do 00 ao 08: DDL, staging, carga, validação, DML, DQL, views e rotinas. O `00_completo.sql` recria tudo do zero em 1 a 2 minutos."

### Parte 2 — como povoamos e validamos (critério 6, cerca de 1 min)

5. **Povoamento:**
   - **Base real:** "As 603 mil linhas da PRF entram numa tabela de staging, como texto, e são distribuídas com `INSERT … SELECT`, aplicando 13 regras de limpeza (R0 a R12). Exemplos: o id '6e+05' vira 600000, 'NA' vira vazio, o km com vírgula vira número e idade acima de 110 vira vazio."
   - **Massa fictícia:** "o `05_dml_exemplos.sql` cria 2 acidentes completos, faz UPDATEs, um ROLLBACK de demonstração e um expurgo controlado." Rode a **AL3**: o acidente fictício 9000001, em Salvador, com 4 pessoas.
6. **Validação:** "O `04_validacao.sql` compara o **esperado**, medido no CSV por um script independente em Python, com o **obtido** no banco: são 58 verificações, com 0 divergências." Rode a **AL2** ao vivo: dados da PRF e regras de negócio, tudo "OK".
7. **Integridade ao vivo.** Diga antes: "agora o banco vai recusar".
   - **AL4a:** duas causas principais no mesmo acidente → **1062**. "A UNIQUE sobre a coluna gerada `marcador_principal` só deixa uma principal por acidente."
   - **AL4b:** condutor sem veículo → **3819**, `ck_pessoa_envolvido_veiculo`.
   - (se der tempo) **AL4c:** UOP que não existe → **1452**.
   - (se der tempo) **AL4d:** apagar um acidente que tem dependentes → **1451** (RESTRICT).

**Não rode a seção A do `04_validacao.sql` ao vivo.** O acidente fictício do `05` entra na contagem, e aparecem 6 linhas "DIVERGENTE". A **AL2** separa os dados da PRF (id < 9.000.001) e dá tudo "OK".

## Seu destaque técnico (critério 7) — cerca de 50 s

1. **Abra com:** "Meu destaque técnico: **listas pequenas e fixas viraram CHECK**, e não tabela."
2. **O quê:** "A fase do dia (4 valores) e a condição meteorológica (10 valores) eram tabelas de catálogo. Viraram colunas de `acidente` com CHECK. São duas tabelas a menos e um JOIN a menos: a Q04 passou a ler **11,7% menos linhas**."
3. **Critério do grupo:** "Vira **tabela** quando traz informação junto ou quando a lista é grande ou muda, como as 70 causas. Vira **CHECK** quando a lista é pequena e fixa."
4. **Prova:** rode a **AL5**: "Madrugada" → **Error 3819**, `ck_acidente_fase_dia`. Se quiser, mostre também a lista na aba **Restrições** da tabela `acidente`.
5. **O cuidado que fez diferença:** rode a **AL6**, que dá **1**.
   "A colação do banco ignora maiúsculas e acentos, então o CHECK aceitaria 'pleno dia', minúsculo. A planilha tinha 'Pleno dia' e 'Pleno Dia' misturados. Por isso a carga padroniza a grafia (regra R12, 40.284 acidentes)."

   Rode a **AL7**: só 4 grafias no banco.

## Perguntas que podem cair para você

- **Como o banco garante uma única causa principal?** CHECK não enxerga outras linhas. Por isso existe a coluna gerada `marcador_principal = IF(principal, id_acidente, NULL)`, com UNIQUE. O MySQL aceita vários NULL, mas não dois valores iguais.
- **Que CHECKs existem?** São 23:
  - domínios: sexo, estado físico, sentido, fase do dia, condição, traçado;
  - faixas: idade de 0 a 110, BR de 1 a 499, coordenadas dentro do Brasil;
  - regras entre colunas: km exige BR; condutor e passageiro têm veículo.
- **Por que ON DELETE RESTRICT e não CASCADE?** Para não apagar dado sem querer. A exclusão é explícita, filho → pai, numa transação (a procedure que Cláudio apresenta).
- **Por que DECIMAL e não FLOAT?** DECIMAL é exato: a latitude tem 10 casas sem erro de arredondamento.
- **Para que a colação `utf8mb4_0900_ai_ci`?** Guarda qualquer acento e busca sem diferenciar acento e maiúscula: "sao paulo" encontra "SÃO PAULO".
- **Que dados sujos vocês acharam?**
  - id em notação científica;
  - "NA" como texto;
  - 282 idades acima de 110;
  - 10.122 anos de fabricação 0;
  - 8.070 marcas "Não Informado".
- **Por que aparece "LesÃµes" na aba Restrições?** É um defeito de exibição do `information_schema` do MySQL. A restrição está certa: a **AL8** (`SHOW CREATE TABLE`) mostra "Lesões".

## Se algo der errado

- **"DIVERGENTE" na AL2:** rode a AL3 e veja se há acidente de teste extra ou incompleto.
- **Código da procedure vazio:** falta o `GRANT SHOW_ROUTINE` na VM (Miguel) ou abra o `sql/08_rotinas.sql`.
- **Acentos estranhos nas Restrições:** rode a **AL8**.
- **O DBeaver pede confirmação:** confirme. Nos comandos "DEVE FALHAR", o erro é o resultado esperado e nada é gravado.

## Para estudar

- **Guia de arguição:** perguntas 18, 21, 24 a 29, 31 a 33 e 49.
- **Relatório:** páginas 13 a 17 (dicionário de dados), 18 (destaques do DDL e carga) e 19 (validação e DML).
