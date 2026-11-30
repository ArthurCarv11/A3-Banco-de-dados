"""
paginas/painel.py — Painel gerencial em formato de dashboard.

As consultas continuam vindo de sql/06_dql_consultas.sql (marcadores
"-- @Qnn | título"): o que roda no DBeaver é exatamente o que roda aqui.
Esta tela só escolhe QUAIS consultas mostrar, dá nomes em português às colunas,
formata os números no padrão brasileiro e desenha os gráficos.

Visual: tema monocromático (preto, branco e cinzas) — uma cor por gráfico,
mapas de calor em tons de cinza; nenhuma cor "decorativa".
"""

from datetime import date

import altair as alt
import mysql.connector
import pandas as pd
import streamlit as st

import db
from componentes import erro_mysql
from visual import cabecalho, cartao, decimal, inteiro, municipio, numeros_de_capa, tabela

# Cores: o painel NÃO decide o tema no Python. Os gráficos são SVG e o CSS
# abaixo pinta cada camada com light-dark(<claro>, <escuro>), que segue o tema
# ativo na hora — inclusive quando ele é trocado pelo menu ⋮ → Settings.
#   claro: cartões brancos; barras, linhas e números em preto
#   escuro: cartões cinza-escuro; barras, linhas e números em branco
MARINHO = "#171717"          # cor de reserva no spec (o CSS sobrescreve)
MESES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
MESES_LONGOS = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto",
                "Setembro", "Outubro", "Novembro", "Dezembro"]


# -----------------------------------------------------------------------------
# Gráficos (Altair → SVG). Cada camada recebe um nome ("barra", "valor"...):
# o Vega vira classe "<nome>_marks" no SVG, e o CSS colore pelo tema.
# -----------------------------------------------------------------------------
def _eixo_valor(titulo: str | None, casas: int = 0) -> alt.Axis:
    if casas:   # 11.15 → 11,15
        return alt.Axis(title=titulo, format=f".{casas}f", labelExpr="replace(datum.label, '.', ',')",
                        domain=False, ticks=False)
    return alt.Axis(title=titulo, format=",d", labelExpr="replace(datum.label, /,/g, '.')",
                    domain=False, ticks=False)


def _mostrar(grafico):
    st.altair_chart(grafico.configure_view(strokeWidth=0)
                    .configure(background="transparent", font="Inter, sans-serif"), width="stretch")


def barras(df, categoria, valor, titulo_valor, dica, casas=0, ordenar=True, sufixo=""):
    """Ranking em barras horizontais: o nome fica EM CIMA de cada barra (nomes
    longos não roubam espaço do gráfico) e o valor fica no fim da barra."""
    df = df.copy()
    df["_valor_txt"] = df[valor].map(lambda v: (decimal(v, casas) if casas else inteiro(v)) + sufixo)
    ordem = list(df.sort_values(valor, ascending=False)[categoria]) if ordenar else list(df[categoria])
    maximo = float(df[valor].max()) * 1.12          # folga para o número no fim da barra
    y = alt.Y(f"{categoria}:N", sort=ordem, title=None, axis=None,
              scale=alt.Scale(paddingInner=0.25, paddingOuter=0.1))
    x = alt.X(f"{valor}:Q", axis=None, scale=alt.Scale(domain=[0, maximo]))
    base = alt.Chart(df).encode(y=y, tooltip=dica)
    nomes = base.mark_text(align="left", baseline="bottom", dy=-7, fontSize=13) \
        .encode(x=alt.value(0), text=f"{categoria}:N").properties(name="rotulo")
    barra = base.mark_bar(color=MARINHO, cornerRadiusEnd=4, size=10, yOffset=6) \
        .encode(x=x).properties(name="barra")
    numero = base.mark_text(align="left", dx=6, dy=6, fontSize=12, fontWeight=600) \
        .encode(x=x, text="_valor_txt:N").properties(name="valor")
    _mostrar(alt.layer(nomes, barra, numero).properties(height=46 * len(df) + 10))


def colunas(df, categoria, valor, titulo_valor, dica, ordem):
    """Colunas verticais na ordem dada (ex.: dias da semana)."""
    _mostrar(alt.Chart(df).mark_bar(color=MARINHO, cornerRadiusEnd=4, size=26)
             .encode(x=alt.X(f"{categoria}:N", sort=ordem, title=None,
                             axis=alt.Axis(labelAngle=0, labelOverlap=False, domain=False, ticks=False)),
                     y=alt.Y(f"{valor}:Q", axis=_eixo_valor(titulo_valor)),
                     tooltip=dica)
             .properties(height=260, name="barra"))


def linha(df, x, y, titulo_y, dica, ordem):
    """Linha de 2px com pontos; rótulos do eixo X na horizontal."""
    base = alt.Chart(df).encode(
        x=alt.X(f"{x}:N", sort=ordem, title=None,
                axis=alt.Axis(labelAngle=0, labelOverlap=False, domain=False, ticks=False)),
        y=alt.Y(f"{y}:Q", axis=_eixo_valor(titulo_y)),
        tooltip=dica)
    _mostrar(alt.layer(base.mark_line(color=MARINHO, strokeWidth=2).properties(name="linha"),
                       base.mark_point(color=MARINHO, filled=True, size=64).properties(name="ponto"))
             .properties(height=240))


def calor(df, linha_, coluna, valor, ordem_linhas, ordem_colunas, dica):
    """Mapa de calor: a cor vem do tema (CSS) e a intensidade, da opacidade;
    o número aparece em cada célula, claro nas fortes e escuro nas fracas."""
    limite = df[valor].max() * 0.55
    base = alt.Chart(df).encode(
        x=alt.X(f"{coluna}:N", sort=ordem_colunas, title=None,
                axis=alt.Axis(labelAngle=0, labelOverlap=False, domain=False, ticks=False,
                              orient="top", labelLimit=120),
                scale=alt.Scale(paddingInner=0.04)),
        y=alt.Y(f"{linha_}:N", sort=ordem_linhas, title=None,
                axis=alt.Axis(domain=False, ticks=False, labelPadding=8),
                scale=alt.Scale(paddingInner=0.06)),
        tooltip=dica)
    celulas = base.mark_rect(cornerRadius=4, color=MARINHO).encode(
        opacity=alt.Opacity(f"{valor}:Q", legend=None, scale=alt.Scale(range=[0.07, 1]))
    ).properties(name="celula")
    forte = base.transform_filter(f"datum['{valor}'] > {limite}") \
        .mark_text(fontSize=12, fontWeight=600).encode(text="rotulo:N").properties(name="txtforte")
    fraco = base.transform_filter(f"datum['{valor}'] <= {limite}") \
        .mark_text(fontSize=12).encode(text="rotulo:N").properties(name="txtfraco")
    _mostrar(alt.layer(celulas, forte, fraco).properties(height=46 * len(ordem_linhas) + 40))


@st.cache_data(show_spinner=False)
def _ler_consultas(versao: float) -> dict:
    return {q["codigo"]: q for q in db.carregar_consultas_dql()}


def _consultas() -> dict:
    """Relê o 06_dql_consultas.sql sempre que o arquivo muda (a data de
    modificação entra na chave do cache)."""
    return _ler_consultas(db.ARQUIVO_DQL.stat().st_mtime)


@st.cache_data(ttl=300, show_spinner="Consultando o banco…")
def rodar(codigo: str, data_ini: date, data_fim: date, estado: str = "Não Informado") -> pd.DataFrame:
    """Executa a consulta do arquivo 06 (parâmetros @data_ini, @data_fim, @estado)."""
    return db.executar_dql(_consultas()[codigo]["sql"], data_ini, data_fim, estado=estado)


@st.cache_data(ttl=300, show_spinner=False)
def indicadores(data_ini: date, data_fim: date) -> dict:
    return db.indicadores(data_ini, data_fim)


# -----------------------------------------------------------------------------
# Cabeçalho e filtros
# -----------------------------------------------------------------------------
cabecalho("Painel gerencial", "Sinistros nas rodovias federais · PRF 2024")

f1, f2, f3 = st.columns([2, 3, 1], vertical_alignment="bottom")
periodo = f1.date_input("Período", (date(2024, 1, 1), date(2024, 12, 31)), format="DD/MM/YYYY")
data_ini, data_fim = (periodo if isinstance(periodo, tuple) and len(periodo) == 2
                      else (date(2024, 1, 1), date(2024, 12, 31)))
secao = f2.segmented_control("Seção", ["Visão geral", "Quando", "Onde", "Quem e como", "Vítimas"],
                             default="Visão geral", required=True)
if f3.button("Atualizar", icon=":material/refresh:", width="stretch"):
    st.cache_data.clear()

try:
    # ---------------------------------------------------------------- números de capa
    kpi = indicadores(data_ini, data_fim)
    capa = [("Acidentes", kpi["acidentes"]), ("Pessoas", kpi["pessoas"]),
            ("Ilesos", kpi["ilesos"]), ("Feridos leves", kpi["feridos_leves"]),
            ("Feridos graves", kpi["feridos_graves"]), ("Óbitos", kpi["obitos"])]
    numeros_de_capa([(r, inteiro(v)) for r, v in capa], "kpi")

    # ================================================================ VISÃO GERAL
    if secao == "Visão geral":
        q02 = rodar("Q02", data_ini, data_fim).copy()
        q02["Causa principal"] = q02["causa_principal"]
        q02["Acidentes "] = q02["acidentes"].map(inteiro)
        q02["% dos acidentes"] = q02["pct_acidentes"].map(lambda v: decimal(v) + "%")
        q02["Óbitos "] = q02["obitos"].map(inteiro)
        dica = [alt.Tooltip("Causa principal:N"), alt.Tooltip("Acidentes :N"),
                alt.Tooltip("% dos acidentes:N"), alt.Tooltip("Óbitos :N")]
        e, d = st.columns(2)
        with e:
            with cartao("causas_freq", "Causas mais frequentes", "acidentes pela causa principal", "Q02"):
                barras(q02.nlargest(10, "acidentes"), "Causa principal", "acidentes", "acidentes", dica)
        with d:
            with cartao("causas_letais", "Causas que mais matam", "óbitos nos acidentes de cada causa", "Q02"):
                barras(q02.nlargest(10, "obitos"), "Causa principal", "obitos", "óbitos", dica)

        q10 = rodar("Q10", data_ini, data_fim).set_index("uso_solo")
        e, d = st.columns([1, 2])
        with e:
            with cartao("urbano_rural", "Área rural × urbana", "óbitos a cada 100 acidentes", "Q10"):
                for area in ("Rural", "Urbano"):
                    if area in q10.index:
                        r = q10.loc[area]
                        st.html(f'<div class="heroi-val">{decimal(r["obitos_por_100_acidentes"], 2)}</div>'
                                f'<div class="heroi-rot">{area} · {inteiro(r["acidentes"])} acidentes '
                                f'({decimal(r["pct_acidentes"], 0)}%) · {inteiro(r["obitos"])} óbitos</div>'
                                '<div style="height:14px"></div>')
        with d:
            with cartao("mensal", "Acidentes e óbitos por mês", "escolha uma UF ou veja o Brasil todo", "Q01"):
                q01 = rodar("Q01", data_ini, data_fim)
                ufs = ["Brasil (todas)"] + sorted(q01["uf"].unique())
                uf = st.selectbox("UF", ufs, label_visibility="collapsed")
                mensal = (q01 if uf == "Brasil (todas)" else q01[q01["uf"] == uf]) \
                    .groupby("mes", as_index=False)[["acidentes", "obitos"]].sum()
                mensal["Mês"] = mensal["mes"].map(lambda m: MESES[int(m[5:7]) - 1])
                mensal["Mês completo"] = mensal["mes"].map(lambda m: f"{MESES_LONGOS[int(m[5:7]) - 1]}/{m[:4]}")
                mensal["Acidentes "] = mensal["acidentes"].map(inteiro)
                mensal["Óbitos "] = mensal["obitos"].map(inteiro)
                dica_m = [alt.Tooltip("Mês completo:N", title="Mês"), alt.Tooltip("Acidentes :N"),
                          alt.Tooltip("Óbitos :N")]
                ordem = [MESES[int(m[5:7]) - 1] for m in sorted(mensal["mes"])]
                medida = st.segmented_control("Medida", ["Acidentes", "Óbitos"], default="Acidentes",
                                              required=True, label_visibility="collapsed")
                linha(mensal, "Mês", "acidentes" if medida == "Acidentes" else "obitos",
                      medida.lower(), dica_m, ordem)

    # ================================================================ QUANDO
    elif secao == "Quando":
        q15 = rodar("Q15", data_ini, data_fim).copy()
        q15["Hora"] = q15["hora"].map(lambda h: f"{int(h)}h")
        q15["Acidentes "] = q15["acidentes"].map(inteiro)
        q15["Com mortos"] = q15["com_mortos"].map(inteiro)
        with cartao("hora", "Acidentes por hora do dia", "picos às 7h e às 18h", "Q15"):
            linha(q15, "Hora", "acidentes", "acidentes",
                  [alt.Tooltip("Hora:N"), alt.Tooltip("Acidentes :N"), alt.Tooltip("Com mortos:N")],
                  list(q15["Hora"]))

        e, d = st.columns(2)
        with e:
            q12 = rodar("Q12", data_ini, data_fim).copy()
            curtos = {"domingo": "Dom", "segunda": "Seg", "terça": "Ter", "quarta": "Qua",
                      "quinta": "Qui", "sexta": "Sex", "sábado": "Sáb"}
            q12["Dia"] = q12["dia_semana"].map(lambda d: curtos.get(d.split("-")[0], d[:3].title()))
            q12["Dia da semana"] = q12["dia_semana"].str.capitalize()
            q12["Acidentes "] = q12["acidentes"].map(inteiro)
            q12["Óbitos "] = q12["obitos"].map(inteiro)
            dica = [alt.Tooltip("Dia da semana:N"), alt.Tooltip("Acidentes :N"), alt.Tooltip("Óbitos :N")]
            with cartao("dia", "Óbitos por dia da semana", "o fim de semana é o mais letal", "Q12"):
                colunas(q12, "Dia", "obitos", "óbitos", dica, list(q12["Dia"]))
        with d:
            q04 = rodar("Q04", data_ini, data_fim)
            fases = ["Amanhecer", "Pleno Dia", "Anoitecer", "Plena Noite"]
            principais = list(q04.groupby("condicao")["acidentes"].sum().nlargest(6).index)
            q04 = q04[q04["condicao"].isin(principais)].copy()
            q04["rotulo"] = q04["acidentes"].map(inteiro)
            dica = [alt.Tooltip("fase_dia:N", title="Fase do dia"), alt.Tooltip("condicao:N", title="Tempo"),
                    alt.Tooltip("rotulo:N", title="Acidentes")]
            with cartao("fase", "Fase do dia × tempo", "acidentes; as 6 condições mais comuns", "Q04"):
                calor(q04, "condicao", "fase_dia", "acidentes", principais, fases, dica)

    # ================================================================ ONDE
    elif secao == "Onde":
        e, d = st.columns(2)
        with e:
            q09 = rodar("Q09", data_ini, data_fim).head(10)
            with cartao("trechos", "Trechos mais letais", "BR e segmento de 10 km", "Q09"):
                tabela(pd.DataFrame({
                    "Rodovia": "BR-" + q09["br"].astype(int).astype(str).str.zfill(3) + " / " + q09["uf"],
                    "Trecho": "km " + q09["km_inicio"].astype(int).astype(str) + " a "
                              + (q09["km_inicio"].astype(int) + 10).astype(str),
                    "Acidentes": q09["acidentes"].map(inteiro),
                    "Óbitos": q09["obitos"].map(inteiro)}))
        with d:
            q17 = rodar("Q17", data_ini, data_fim).head(10).copy()
            q17["Município"] = municipio(q17["municipio"]) + " (" + q17["uf"] + ")"
            q17["Acidentes "] = q17["acidentes"].map(inteiro)
            q17["Óbitos "] = q17["obitos"].map(inteiro)
            with cartao("municipios", "Municípios com mais acidentes", "", "Q17"):
                barras(q17, "Município", "acidentes", "acidentes",
                       [alt.Tooltip("Município:N"), alt.Tooltip("Acidentes :N"), alt.Tooltip("Óbitos :N")])

        e, d = st.columns(2)
        with e:
            q07 = rodar("Q07", data_ini, data_fim).head(15).copy()
            q07["Superintendência"] = q07["superintendencia"]
            q07["Acidentes "] = q07["acidentes"].map(inteiro)
            q07["Óbitos "] = q07["obitos"].map(inteiro)
            with cartao("superint", "Superintendências com mais acidentes", "as 15 primeiras", "Q07"):
                barras(q07, "Superintendência", "acidentes", "acidentes",
                       [alt.Tooltip("Superintendência:N"), alt.Tooltip("Acidentes :N"), alt.Tooltip("Óbitos :N")])
        with d:
            q06 = rodar("Q06", data_ini, data_fim).copy()
            q06["Traçado"] = q06["tracado"]
            q06["Óbitos "] = q06["obitos"].map(inteiro)
            q06["Por 100 acidentes"] = q06["obitos_por_100_acidentes"].map(decimal)
            with cartao("tracado", "Óbitos por traçado da via", "um acidente pode ter mais de um traçado", "Q06"):
                barras(q06, "Traçado", "obitos", "óbitos",
                       [alt.Tooltip("Traçado:N"), alt.Tooltip("Óbitos :N"), alt.Tooltip("Por 100 acidentes:N")])
            q08 = rodar("Q08", data_ini, data_fim).head(5)
            with cartao("uops", "UOPs com mais acidentes", "", "Q08"):
                tabela(pd.DataFrame({"UOP": q08["uop"], "Superintendência": q08["superintendencia"],
                                     "Acidentes": q08["acidentes"].map(inteiro),
                                     "Óbitos": q08["obitos"].map(inteiro)}))

    # ================================================================ QUEM E COMO
    elif secao == "Quem e como":
        e, d = st.columns(2)
        with e:
            q03 = rodar("Q03", data_ini, data_fim).head(10).copy()
            q03["Tipo de veículo"] = q03["tipo_veiculo"]
            q03["Ocupantes "] = q03["ocupantes"].map(inteiro)
            q03["Óbitos "] = q03["obitos"].map(inteiro)
            q03["Letalidade"] = q03["pct_obito"].map(lambda v: decimal(v) + "% dos ocupantes")
            with cartao("veiculos", "Óbitos por tipo de veículo", "passe o mouse para ver a letalidade", "Q03"):
                barras(q03, "Tipo de veículo", "obitos", "óbitos",
                       [alt.Tooltip("Tipo de veículo:N"), alt.Tooltip("Óbitos :N"),
                        alt.Tooltip("Ocupantes :N"), alt.Tooltip("Letalidade:N")])
        with d:
            q13 = rodar("Q13", data_ini, data_fim)
            q13 = q13[q13["acidentes"] >= 100].head(8).copy()
            q13["Primeiro evento"] = q13["primeiro_evento"]
            q13["Acidentes "] = q13["acidentes"].map(inteiro)
            q13["Óbitos por 100 acidentes"] = q13["obitos_por_100_acidentes"].map(decimal)
            with cartao("evento", "Primeiro evento mais letal", "óbitos a cada 100 acidentes", "Q13"):
                barras(q13, "Primeiro evento", "obitos_por_100_acidentes", "óbitos por 100 acidentes",
                       [alt.Tooltip("Primeiro evento:N"), alt.Tooltip("Acidentes :N"),
                        alt.Tooltip("Óbitos por 100 acidentes:N")], casas=1)

        q14 = rodar("Q14", data_ini, data_fim)
        faixas = {"00-17": "0 a 17 anos", "18-29": "18 a 29", "30-44": "30 a 44", "45-59": "45 a 59",
                  "60+": "60 ou mais", "(não informada)": "Não informada"}
        papeis = {"condutores": "Condutores", "passageiros": "Passageiros", "pedestres": "Pedestres",
                  "cavaleiros": "Cavaleiros"}
        longo = q14.melt(id_vars="faixa_etaria", value_vars=list(papeis), var_name="papel", value_name="obitos")
        longo["Faixa etária"] = longo["faixa_etaria"].map(faixas)
        longo["Envolvido"] = longo["papel"].map(papeis)
        longo["rotulo"] = longo["obitos"].map(inteiro)
        e, d = st.columns(2)
        with e:
            with cartao("faixa", "Quem morre nas rodovias", "óbitos por faixa etária e papel no acidente", "Q14"):
                calor(longo, "Faixa etária", "Envolvido", "obitos", list(faixas.values()), list(papeis.values()),
                      [alt.Tooltip("Faixa etária:N"), alt.Tooltip("Envolvido:N"),
                       alt.Tooltip("rotulo:N", title="Óbitos")])
        with d:
            q05 = rodar("Q05", data_ini, data_fim)
            with cartao("idade", "Idade média por estado físico e sexo", "", "Q05"):
                tabela(pd.DataFrame({"Estado físico": q05["estado_fisico"], "Sexo": q05["sexo"],
                                     "Pessoas": q05["pessoas"].map(inteiro),
                                     "Idade média": q05["idade_media"].map(decimal)}), altura=36 * (len(q05) + 1) + 4)

        e, d = st.columns(2)
        with e:
            q22 = rodar("Q22", data_ini, data_fim)
            sem_ano = q22.loc[q22["faixa_idade"] == "(não informado)", "veiculos"].sum()
            q22 = q22[q22["faixa_idade"] != "(não informado)"].copy()
            q22["Idade do veículo"] = q22["faixa_idade"].map(
                lambda f: "21 anos ou mais" if f.startswith("21") else
                f"{int(f[:2])} a {int(f[3:5])} anos")
            q22["Veículos "] = q22["veiculos"].map(inteiro)
            q22["Ocupantes "] = q22["ocupantes"].map(inteiro)
            q22["Óbitos "] = q22["obitos"].map(inteiro)
            with cartao("frota", "Idade da frota envolvida",
                        "% dos ocupantes que morreram, pela idade do veículo no acidente", "Q22"):
                barras(q22, "Idade do veículo", "pct_obito", "% de óbitos",
                       [alt.Tooltip("Idade do veículo:N"), alt.Tooltip("Veículos :N"),
                        alt.Tooltip("Ocupantes :N"), alt.Tooltip("Óbitos :N")], casas=2, ordenar=False,
                       sufixo="%")
                st.caption(f"{inteiro(sem_ano)} veículos sem ano de fabricação ficam de fora.")
        with d:
            q23 = rodar("Q23", data_ini, data_fim).copy()
            q23["Marca"] = q23["marca"].map(lambda m: m if len(m) <= 3 else m.title())
            q23["Veículos "] = q23["veiculos"].map(inteiro)
            q23["Em acidentes fatais"] = q23["em_acidentes_fatais"].map(inteiro)
            q23["% da marca"] = q23["pct_fatais"].map(lambda v: decimal(v) + "% dos veículos da marca")
            with cartao("marcas", "Marcas em acidentes com morte",
                        "veículos de cada marca em acidentes com vítimas fatais · as 15 primeiras", "Q23"):
                barras(q23, "Marca", "em_acidentes_fatais", "veículos",
                       [alt.Tooltip("Marca:N"), alt.Tooltip("Em acidentes fatais:N"),
                        alt.Tooltip("Veículos :N", title="Veículos no total"), alt.Tooltip("% da marca:N")])

    # ================================================================ VÍTIMAS
    else:
        q21 = rodar("Q21", data_ini, data_fim).set_index("sexo")
        total_obitos = q21["obitos"].sum() or 1
        e, d = st.columns([1, 2])
        with e:
            with cartao("sexo_obitos", "Óbitos por sexo", "parcela dos mortos no período", "Q21"):
                for sexo, nome in (("Masculino", "Homens"), ("Feminino", "Mulheres")):
                    if sexo in q21.index:
                        r = q21.loc[sexo]
                        st.html(f'<div class="heroi-val">{decimal(100 * r["obitos"] / total_obitos, 0)}%</div>'
                                f'<div class="heroi-rot">{nome} · {inteiro(r["obitos"])} óbitos · '
                                f'morrem {decimal(r["pct_obito"], 2)}% dos envolvidos</div>'
                                '<div style="height:14px"></div>')
        with d:
            with cartao("sexo_tabela", "Vítimas por sexo", "estado físico de todos os envolvidos", "Q21"):
                tabela(pd.DataFrame({
                    "Sexo": [s if s != "(não informado)" else "Não informado" for s in q21.index],
                    "Pessoas": q21["pessoas"].map(inteiro).values,
                    "Ilesos": q21["ilesos"].map(inteiro).values,
                    "Feridos": q21["feridos"].map(inteiro).values,
                    "Óbitos": q21["obitos"].map(inteiro).values,
                    "% de óbitos": q21["pct_obito"].map(lambda v: decimal(v, 2) + "%").values}))

        estado = st.selectbox("Estado físico das vítimas", db.ESTADOS_FISICOS,
                              index=db.ESTADOS_FISICOS.index("Óbito"))
        q20 = rodar("Q20", data_ini, data_fim, estado).head(15)
        with cartao("vitimas", f"Acidentes com mais pessoas em “{estado}”",
                    "os 15 primeiros do período", "Q20"):
            tabela(pd.DataFrame({
                "Id": q20["id"].astype(str),
                "Data": pd.to_datetime(q20["data"]).dt.strftime("%d/%m/%Y"),
                "Município": municipio(q20["municipio"]) + " (" + q20["uf"] + ")",
                "Classificação": q20["classificacao"],
                f"Pessoas em “{estado}”": q20["pessoas_no_estado"].map(inteiro),
                "Pessoas no acidente": q20["pessoas_no_acidente"].map(inteiro)}))

except mysql.connector.Error as e:
    erro_mysql(e)
