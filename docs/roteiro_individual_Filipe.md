# Roteiro individual — Filipe Albuquerque Oliveira

> A3 · Time Índice — Grupo 4 · USUPORT · use junto com o roteiro geral. As consultas A1 a A3, F1 e F2 estão no `consultas_demo_dbeaver.sql`.

| | |
|---|---|
| **Seus blocos** | 4 — Normalização (6:00–8:30) · 8 — Uso gerencial (16:45–17:45) |
| **Critérios do barema** | 5 (normalização) · 2 e 3 no bloco 8 · 7 (seu destaque: índice de cobertura) |
| **Você pilota** | Excel com a amostra do ônibus · DBeaver (A1 a A3, F1) · Painel do app |
| **Passagens** | Guilherme te passa: "Agora, como a planilha virou essas tabelas: a normalização, com Filipe." · No fim do bloco 4: "Agora, onde tudo isso roda: Miguel." · Cláudio te passa o bloco 8 · No fim do bloco 8: "Para fechar: Arthur." |

## Antes da apresentação

- Deixe a amostra do ônibus aberta no Excel (a mesma que Arthur usa na abertura).
- No DBeaver, deixe o cursor na **A1**.
- Abra o **Painel** do app uma vez antes de começar: a primeira carga leva alguns segundos.

## Bloco 4 — Normalização (6:00–8:30) · critério 5

O barema pede **as formas normais aplicadas e as decisões tomadas**. Use o ônibus como fio condutor.

1. **Tela: a amostra no Excel.**
   - **1FN (valores atômicos):** "Olhem a coluna `tracado_via`: 'Declive;Reta', dois valores numa célula. Isso viola a 1FN; quebramos em uma linha por valor. O km '286,5' e as coordenadas vinham como texto com vírgula e viraram DECIMAL."
   - **2FN (sem dependência parcial):** "A chave dessa planilha é a combinação (acidente, pessoa, veículo, causa, ordem do tipo, traçado): nenhuma coluna sozinha identifica a linha. Mas a data, o município e o km dependem **só do acidente**, e por isso se repetem 1.540 vezes. A idade e o sexo dependem só da pessoa; o tipo, de (acidente, ordem). Cada dependência parcial virou uma tabela: `acidente`, `pessoa`, `veiculo`, `causa_acidente`, `acidente_tipo` e `acidente_tracado`."
2. **Tela: DBeaver, A1.** "O ônibus: 1.540 linhas viram **74**: 1 acidente, 53 pessoas, 7 veículos, 4 causas, 7 tipos e 2 traçados."
3. **3FN (sem dependência transitiva):**
   - "Acidente → UOP → delegacia → superintendência era transitivo e virou 3 tabelas. O acidente guarda **só a UOP**, e o resto vem por JOIN." Rode a **A2**: UOP01-DEL11-MG, DEL11-MG, SPRF-MG.
   - "Data → dia da semana, e estado físico → mortos: esses atributos são **calculados**, não guardados."
   - "Município → UF: a UF é um fato do município. Criamos a tabela `cidade`, com chave (nome, UF), porque há 36 nomes de município repetidos em UFs diferentes."
4. **Anomalias que deixaram de existir:**
   - de **atualização**: corrigir o km agora é mudar 1 linha, não 1.540;
   - de **inserção**: dá para cadastrar uma UOP ou uma causa sem precisar de um acidente;
   - de **exclusão**: apagar um acidente não apaga a informação de a qual delegacia a UOP pertence.
5. **Decisões conscientes** (é aqui que se ganha o "Pleno"):
   1. "O acidente guarda **só a UOP**. Os 112 acidentes sem UOP ficam sem unidade. Em 109 deles, a PRF tinha informado só a delegacia ou a superintendência, e essa informação não é guardada: 0,15% da base, registrado na validação." Rode a **A3**: 73.156 acidentes, 112 sem UOP. "Avaliamos um arco exclusivo com três colunas, mas ele deixaria duas colunas vazias em mais de 99% das linhas."
   2. "A **classificação** do acidente foi mantida, porque é o registro oficial da PRF. A coerência com as pessoas é garantida por trigger; Miguel mostra daqui a pouco."
   3. "A pessoa guarda o acidente **e** o veículo, uma redundância controlada por uma FK composta; Arthur mostra no fim."
6. **Passagem:** "Agora, onde tudo isso roda: Miguel."

## Bloco 8 — Uso gerencial (16:45–17:45) · critérios 2 e 3

**Tela: o Painel do app** (barra lateral → **Painel gerencial**).

1. **Indicadores do topo:** 73.157 acidentes e 6.161 óbitos. Se perguntarem: são os 73.156 da PRF mais o acidente fictício de teste.
2. **Q02** (seção **Visão geral**, a que abre primeiro): "É o exemplo que o edital pede: volume por categoria num intervalo de datas. A causa mais frequente é 'Reação tardia ou ineficiente do condutor' (10.920 acidentes, 14,9%). Mas 'Transitar na contramão' tem só 3,4% dos acidentes e **923 mortes**: é a mais letal."
3. **Seção Vítimas** (botão no topo, ao lado de "Quem e como"): primeiro a **Q21**, "homens são **81% dos mortos**". Logo abaixo, a **Q20**, com o estado físico já em **Óbito**.
   "Os acidentes com mais mortes no ano: o ônibus de Teófilo Otoni, com 37, e o segundo foi aqui na Bahia: **Gavião, em 7 de janeiro de 2024, com 23 mortes**."
4. "O painel roda o **mesmo arquivo** `06_dql_consultas.sql` que usamos no DBeaver: o SQL fica num lugar só."

### Seu destaque técnico (critério 7) — cerca de 30 s

1. **Abra com:** "Meu destaque técnico é o **índice de cobertura**."
2. **O que é:** "A soma de vítimas por acidente aparece em quase todas as consultas. Criamos o índice `idx_pessoa_acidente_estado (id_acidente, estado_fisico)`: ele já contém as duas colunas que essa conta usa, então o MySQL responde **lendo só o índice**, sem abrir a tabela de 179 mil pessoas."
3. **Prova:** no DBeaver, rode a **F1**: `key = idx_pessoa_acidente_estado` e, em **Extra**, **Using index**. "Medimos de **31% a 48%** de ganho."
4. **Passagem:** "Para fechar: Arthur."

## Perguntas que podem cair para você

- **O que é 1FN, 2FN e 3FN aqui?** 1FN: valores atômicos (o traçado). 2FN: nada depende de só parte da chave (data → só acidente). 3FN: nada não-chave depende de outro não-chave (UOP → delegacia; data → dia da semana).
- **A classificação não é derivável das pessoas?** É, e confere em 100%. Mantivemos porque é o registro oficial; as triggers recalculam a cada mudança em `pessoa`.
- **A cidade é exigida pela 3FN?** O nome sozinho não determina a UF (36 homônimos). A UF é um fato do município, com chave natural (nome, UF).
- **Causa, tipo de acidente e tipo de veículo são exigência da 3FN?** Não. É padronização: listas grandes ou que mudam. Corrigir "Semireboque" para "Semirreboque" mudou **uma** linha do catálogo, em vez de 50.449 células da planilha.
- **O que vocês perderam com "só a UOP"?** A unidade de 109 acidentes (0,15%). A validação mostra o número exato (B-R10).
- **O que é um índice de cobertura?** Um índice que contém todas as colunas de que a consulta precisa. O EXPLAIN mostra "Using index". Efeito colateral: o MySQL apagou o índice automático da FK `id_acidente`, porque o novo serve a ela; por isso ele não pode ser removido (erro 1553).

## Se algo der errado

- **Painel demorando:** espere a primeira carga; se apertar o tempo, vá direto à seção Vítimas (Q20).
- **A1/A2 ou F1 com resultado diferente:** o banco da VM não está na versão final. Avise Miguel.

## Para estudar

- **Guia de arguição:** perguntas 8 a 17, 28, 28b, 36, 37, 44 e 50.
- **Relatório:** páginas 9 a 12 (memorial de normalização), 19 e 20 (consultas, de Q01 a Q23) e 20 (desempenho).
