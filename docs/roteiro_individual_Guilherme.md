# Roteiro individual — Guilherme Cabral Teixeira

> A3 · Time Índice — Grupo 4 · USUPORT · use junto com o roteiro geral. As consultas G1 e G2 estão no `consultas_demo_dbeaver.sql`.

| | |
|---|---|
| **Seu bloco** | 3 — DER (3:30–6:00) |
| **Critérios do barema** | 4 (DER), com o Validador técnico · 7 (seu destaque: o traçado da via) · item 1 do edital ("visualização do DER") |
| **Você pilota** | as imagens do DER em tela cheia · DBeaver (G1 e G2) |
| **Passagens** | Arthur te passa: "Agora a parte técnica. Guilherme." · No fim: "Agora, como a planilha virou essas tabelas: a normalização, com Filipe." |

## Antes da apresentação

- Deixe abertos o `docs\der_conceitual.png` e o `docs\der_logico.png`, da pasta `4_apoio\projeto_versao_final`. Teste o zoom (Ctrl + roda do mouse).
- No DBeaver, deixe o cursor na **G1**.

## Bloco 3 — DER (3:30–6:00) · critério 4

O barema pede **entidades, atributos, relacionamentos, chaves e cardinalidades**. Fale de cada um, nessa ordem, **apontando no diagrama**.

**Tela: `der_conceitual.png` em tela cheia.**

1. **Notação** (aponte a legenda, no canto inferior direito):
   "É um DER conceitual em notação de Chen:
   - retângulo é entidade, losango é relacionamento e caixa arredondada é atributo;
   - sublinhado é chave;
   - borda dupla é atributo multivalorado, tracejado é derivado e negrito com sub-caixas é composto;
   - linha dupla é participação total."
2. **Entidades:** **ACIDENTE** no centro, **VEÍCULO** e **PESSOA** à direita, e a hierarquia da PRF embaixo: **UOP**, **DELEGACIA** e **SUPERINTENDÊNCIA**.
3. **Atributos de ACIDENTE:**
   - **Chave:** `id`, o número que a PRF dá ao acidente. Nas outras entidades: `pesid`, `id_veiculo` e `sigla`.
   - **Compostos**, em cima, à esquerda: *local* (BR, km, sentido, município, UF) e *coordenadas* (latitude, longitude).
   - **Multivalorados**, borda dupla, em cima: *causas* (com "principal?", porque uma delas é a principal), *tipos* (com "ordem", porque o acidente é uma sequência de eventos) e *traçado da via*.
   - **Derivados**, tracejados, à esquerda: *dia da semana* (sai da data) e *totais de vítimas* (saem do estado físico de cada pessoa). "Eles **não são guardados**: são calculados."
4. **Relacionamentos e cardinalidades:**
   - *envolve*: um acidente envolve **N veículos** e **N pessoas**. A linha dupla mostra que todo veículo e toda pessoa pertencem a um acidente.
   - *ocupa*: um veículo leva de 0 a N pessoas, e uma pessoa está em **0 ou 1** veículo. Pedestre, testemunha e cavaleiro não estão em veículo (são 6.577 pessoas), e há 17.192 veículos sem ninguém registrado, quase todos semirreboques.
   - *atende*: o acidente é atendido por **0 ou 1 UOP**. Na base, 112 acidentes vieram sem UOP.
   - *subordina*: cada UOP pertence a uma delegacia, e cada delegacia a uma superintendência. Linha dupla: nenhuma fica solta.
5. **Regras que o modelo expressa, tiradas dos dados:**
   - exatamente uma causa principal (73.156 de 73.156);
   - o mesmo tipo pode se repetir em ordens diferentes (1.509 acidentes);
   - a superintendência pode ser de **outra UF** (926 acidentes de Goiás atendidos pela SPRF-DF).

**Tela: `der_logico.png`** (20 s).

6. "No modelo lógico são 13 tabelas:
   - cada multivalorado virou uma tabela associativa: `causa_acidente`, `acidente_tipo` e `acidente_tracado`;
   - o pé de galinha marca o lado N, e a linha tracejada é uma FK opcional (`id_uop`, `id_veiculo`);
   - as cores separam as entidades principais, as associativas, a hierarquia e os catálogos."

## Seu destaque técnico (critério 7) — cerca de 50 s

1. **Abra com:** "Meu destaque técnico é o **traçado da via**: catálogo × tabela associativa."
2. **O problema:** "Na planilha, o traçado vinha com vários valores numa célula só, como 'Aclive;Curva', com até 8 valores. Isso fere a **1FN**, que exige um valor por campo."
3. **A solução:** "A tabela associativa `acidente_tracado (id_acidente, tracado)` guarda uma linha por valor." Rode a **G1** (Ctrl+Enter): o acidente 661235 aparece com **Aclive** e **Curva** em duas linhas.
4. **A decisão da versão 2:** "O traçado tinha também um **catálogo**, uma tabela com os 12 valores possíveis. Como a lista é pequena e não muda, trocamos o catálogo por um **CHECK** dentro da associativa. Isso tira um JOIN, e a Q06 passou a ler **8,2% menos linhas**. Mas a associativa **não pode sumir**: sem ela, voltaria a célula com dois valores."
5. **Prova:** "Agora o banco vai recusar um traçado que não existe." Rode a **G2**. O resultado esperado é **Error 3819**, `ck_acidente_tracado_valor`.

## Perguntas que podem cair para você

- **Quais são os multivalorados e como foram resolvidos?** Causas, tipos (em sequência) e traçado. Cada um virou uma tabela associativa: `causa_acidente`, `acidente_tipo` e `acidente_tracado`.
- **Por que a cidade não aparece no DER conceitual, mas é tabela?** No conceitual, o município faz parte do atributo composto *local*. No lógico, a UF é um fato **do município**, e não do acidente; por isso virou a tabela `cidade`, com chave (nome, UF). Há 36 nomes de município repetidos em UFs diferentes.
- **O que são os derivados e por que não guardar?** Dia da semana e totais de vítimas. Eles dependem de outro atributo (data, estado físico). Guardar abriria espaço para incoerência, como "01/01/2024 = terça".
- **Por que a PK de `acidente_tipo` é (id_acidente, ordem)?** Porque o mesmo tipo pode se repetir, e quem identifica o evento é a **posição** na sequência. Já em `causa_acidente` a PK é (id_acidente, id_causa): a mesma causa não se repete, e as causas não têm ordem.
- **O que é participação total?** Toda instância participa do relacionamento: toda pessoa pertence a um acidente, e toda UOP a uma delegacia.
- **Por que o acidente guarda só a UOP?** A delegacia é um fato da UOP. Repetir a delegacia no acidente seria dependência transitiva (3FN). Filipe aprofunda isso.

## Se algo der errado

- **DER pequeno no projetor:** aumente o zoom (Ctrl + roda do mouse) ou use o relatório, páginas 7 e 8.
- **O DBeaver pede confirmação na G2:** confirme. O erro 3819 é o resultado esperado.

## Para estudar

- **Guia de arguição:** perguntas 4 a 8, 19, 20 e 21.
- **Relatório:** páginas 4 a 6 (regras de negócio), 7 e 8 (DER) e 18 (regra R5, o traçado na carga).
