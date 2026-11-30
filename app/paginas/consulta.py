"""
paginas/consulta.py — READ: filtro e exibição de acidentes, pessoas,
veículos e causas. Ao selecionar um acidente, mostra a ficha completa
(remontada a partir das tabelas normalizadas).

O período fica no topo e vale para as quatro seções. Cada seção tem os seus
filtros num cartão; a busca roda quando se clica em Buscar ou quando
o período muda (o SQL continua todo no db.py, parametrizado).
"""

from datetime import date

import mysql.connector
import pandas as pd
import streamlit as st

import db
from componentes import erro_mysql, mostrar_sql, opcoes
from visual import cabecalho, cartao, data_br, decimal, hora, inteiro, municipio, numeros_de_capa, tabela


@st.cache_data(ttl=600, show_spinner=False)
def _catalogo(nome):
    """Catálogos mudam pouco: guardamos em cache por 10 min."""
    return db.catalogo(nome)


@st.cache_data(ttl=600, show_spinner=False)
def _cidades(uf):
    return db.cidades_da_uf(uf)


log: list = []


def resultado(chave: str, filtros: dict, funcao, buscar: bool = True) -> pd.DataFrame:
    """Os filtros valem quando se clica em Buscar (ou na primeira vez); o
    período do topo vale na hora. O resultado + SQL ficam na sessão: clicar
    numa linha ou trocar de seção não repete a consulta.
    `funcao(filtros_aplicados, log)` faz a busca."""
    aplicados = st.session_state.get(f"{chave}_filtros")
    if buscar or aplicados is None:
        aplicados = filtros
    aplicados = {**aplicados, "data_ini": filtros.get("data_ini"), "data_fim": filtros.get("data_fim")}
    st.session_state[f"{chave}_filtros"] = aplicados
    salvo = st.session_state.get(chave)
    if salvo is None or salvo[0] != aplicados:
        log_busca: list = []
        try:
            df = funcao(aplicados, log_busca)
        except mysql.connector.Error as e:
            erro_mysql(e)
            df = pd.DataFrame()
        st.session_state[chave] = salvo = (aplicados, df, log_busca)
    log.extend(salvo[2])
    return salvo[1]


def formatada(chave: str, df: pd.DataFrame, fazer) -> pd.DataFrame:
    """Tabela já formatada para a tela, guardada na sessão: com dezenas de
    milhares de linhas, formatar a cada clique deixaria a tela lenta."""
    salvo = st.session_state.get(f"{chave}_vista")
    if salvo is None or salvo[0] is not df:
        salvo = (df, fazer(df))
        st.session_state[f"{chave}_vista"] = salvo
    return salvo[1]


def intervalo(coluna, rotulo: str, minimo: int, maximo: int, chave: str):
    """Dois campos opcionais 'de' e 'até': vazio = sem limite daquele lado."""
    a, b = coluna.columns(2)
    de = a.number_input(f"{rotulo} — de", min_value=minimo, max_value=maximo, value=None, step=1,
                        placeholder="qualquer", key=f"{chave}_de")
    ate = b.number_input("até", min_value=minimo, max_value=maximo, value=None, step=1,
                         placeholder="qualquer", key=f"{chave}_ate")
    return de, ate


def ano_ou_traco(a) -> str:
    return "—" if pd.isna(a) else str(int(a))


# -----------------------------------------------------------------------------
# Cabeçalho: período (vale para tudo) e seção
# -----------------------------------------------------------------------------
cabecalho("Consulta", "Acidentes, pessoas, veículos e causas · PRF 2024")
ini_base, fim_base = date(2024, 1, 1), date(2024, 12, 31)
f1, f2 = st.columns([2, 3], vertical_alignment="bottom")
periodo = f1.date_input("Período", (ini_base, fim_base), format="DD/MM/YYYY")
data_ini, data_fim = (periodo if isinstance(periodo, tuple) and len(periodo) == 2 else (ini_base, fim_base))
secao = f2.segmented_control("Seção", ["Acidentes", "Pessoas", "Veículos", "Causas"],
                             default="Acidentes", required=True)

# =============================================================================
# ACIDENTES
# =============================================================================
if secao == "Acidentes":
    with cartao("filtro_acidentes", "Filtros"):
        with st.container():
            c1, c2, c3, c4 = st.columns([2, 2, 1, 1])
            uf = c1.selectbox("UF", [None] + db.UFS, format_func=lambda u: "Todas" if u is None else u)
            ufs = [uf] if uf else []
            cidades = _cidades(uf) if uf else None
            nomes_cid = dict(zip(cidades["id"], cidades["nome"])) if cidades is not None else {}
            id_cidade = c2.selectbox(
                "Município", [None] + list(nomes_cid),
                format_func=lambda i: ("Todos" if uf else "escolha a UF primeiro") if i is None
                else municipio(pd.Series([nomes_cid[i]])).iloc[0],
                disabled=not uf, key=f"cid_{uf}")
            br = c3.number_input("BR", min_value=1, max_value=499, value=None, step=1, placeholder="todas")
            id_direto = c4.number_input("Id do acidente", min_value=1, value=None, step=1, placeholder="todos")
            c5, c6, c7 = st.columns(3)
            classificacoes = c5.multiselect("Classificação", db.CLASSIFICACOES, placeholder="Todas")
            causas = opcoes(_catalogo("causa"))
            id_causa = c6.selectbox("Causa", [None] + list(causas),
                                    format_func=lambda i: "Todas" if i is None else causas[i])
            tipos = opcoes(_catalogo("tipo_acidente"))
            id_tipo = c7.selectbox("Evento (tipo de acidente)", [None] + list(tipos),
                                   format_func=lambda i: "Todos" if i is None else tipos[i])
            c8, c9, c10 = st.columns(3, vertical_alignment="bottom")
            so_principal = c8.checkbox("Causa só como principal")
            buscar = c10.button("Buscar", type="primary", icon=":material/search:", width="stretch",
                                key="buscar_acidentes")

    filtros = {"data_ini": data_ini, "data_fim": data_fim, "ufs": ufs, "id_cidade": id_cidade,
               "br": br, "classificacoes": classificacoes, "id_causa": id_causa,
               "so_principal": so_principal, "id_tipo": id_tipo, "id_acidente": id_direto}
    achados = resultado("res_acidentes", filtros, lambda f, lg: db.buscar_acidentes(f, None, lg), buscar)

    id_ficha = None
    with cartao("lista_acidentes", "Acidentes encontrados",
                f"{inteiro(len(achados))} acidente(s) · clique numa linha para abrir a ficha"):
        if achados.empty:
            st.info("Nenhum acidente encontrado com esses filtros.")
        else:
            vista = formatada("res_acidentes", achados, lambda achados: pd.DataFrame({
                "Id": achados["id"].astype(str),
                "Data": achados["data"].map(data_br),
                "Dia": achados["dia_semana"].astype(str).str.capitalize(),
                "Hora": achados["horario"].map(hora),
                "Município": municipio(achados["municipio"]) + " (" + achados["uf"] + ")",
                "BR / km": achados.apply(lambda r: "—" if pd.isna(r["br"])
                                         else f"BR-{int(r['br']):03d} · km {decimal(r['km'])}", axis=1),
                "Classificação": achados["classificacao"].fillna("—"),
                "Causa principal": achados["causa_principal"].fillna("—"),
                "Pessoas": achados["pessoas"].map(inteiro),
                "Óbitos": achados["mortos"].map(inteiro)}))
            evento = tabela(vista, altura=360, on_select="rerun", selection_mode="single-row")
            linhas = evento.selection.rows if evento else []
            id_ficha = int(achados.iloc[linhas[0]]["id"]) if linhas else None

    # ---- ficha do acidente selecionado -------------------------------------
    if id_ficha:
        f = db.ficha_acidente(id_ficha, log)
        g = f["geral"].iloc[0]
        cidade = municipio(pd.Series([g["municipio"]]))[0]
        st.subheader(f"Acidente {g['id']} — {cidade} ({g['uf']})", anchor=False)
        numeros_de_capa([("Data", data_br(g["data"])), ("Pessoas", inteiro(g["pessoas"])),
                         ("Veículos", inteiro(g["veiculos"])), ("Feridos", inteiro(g["feridos"])),
                         ("Óbitos", inteiro(g["mortos"]))], "ficha")
        local = (f"BR-{int(g['br']):03d}, km {decimal(g['km'])}" if pd.notna(g["br"]) else "sem BR informada")
        with cartao("ficha_geral", "Dados gerais"):
            st.html(
                f'<div class="linha-info"><b>Local:</b> {local} · sentido {g["sentido"]} · '
                f'pista {str(g["tipo_pista"]).lower()} · área {str(g["uso_solo"]).lower()}<br>'
                f'<b>Quando:</b> {str(g["dia_semana"]).capitalize()}, {hora(g["horario"])} · '
                f'{g["fase_dia"]} · tempo: {g["condicao_meteorologica"]}<br>'
                f'<b>Classificação PRF:</b> {g["classificacao"] or "não informada"}<br>'
                f'<b>Unidade PRF:</b> {g["uop"] or "—"} · {g["delegacia"] or "—"} · '
                f'{g["superintendencia"] or "—"}</div>')
        e1, e2, e3 = st.columns([3, 2, 1])
        with e1:
            with cartao("ficha_causas", "Causas"):
                tabela(pd.DataFrame({"Causa": f["causas"]["causa"], "Principal": f["causas"]["principal"]}))
        with e2:
            with cartao("ficha_eventos", "Eventos, na ordem"):
                tabela(pd.DataFrame({"Ordem": f["tipos"]["ordem"].astype(str) + "º",
                                     "Evento": f["tipos"]["tipo"]}))
        with e3:
            with cartao("ficha_tracado", "Traçado"):
                tabela(pd.DataFrame({"Traçado": f["tracados"]["tracado"]}))
        v1, v2 = st.columns([2, 3])
        with v1:
            with cartao("ficha_veiculos", "Veículos"):
                vv = f["veiculos"]
                tabela(pd.DataFrame({"Veículo": vv["id_veiculo"].astype(str), "Tipo": vv["tipo"],
                                     "Marca/modelo": vv["marca"].fillna("—"),
                                     "Ano": vv["ano_fabricacao"].map(ano_ou_traco),
                                     "Ocupantes": vv["ocupantes_registrados"].map(inteiro)}))
        with v2:
            with cartao("ficha_pessoas", "Pessoas"):
                pp = f["pessoas"]
                tabela(pd.DataFrame({"Envolvido": pp["tipo_envolvido"], "Estado físico": pp["estado_fisico"],
                                     "Idade": pp["idade"].map(ano_ou_traco), "Sexo": pp["sexo"],
                                     "Veículo": pp["id_veiculo"].map(lambda a: "sem veículo" if pd.isna(a)
                                                                    else str(int(a))),
                                     "Tipo de veículo": pp["tipo_veiculo"].fillna("—")}))
        with cartao("ficha_mapa", "Localização"):
            st.map(f["geral"].rename(columns={"latitude": "lat", "longitude": "lon"})[["lat", "lon"]]
                   .astype(float), zoom=11, height=260)

# =============================================================================
# PESSOAS
# =============================================================================
elif secao == "Pessoas":
    with cartao("filtro_pessoas", "Filtros"):
        with st.container():
            c1, c2, c3, c4 = st.columns(4)
            ufs_p = c1.multiselect("UF", db.UFS, placeholder="Todas")
            envolvidos = c2.multiselect("Envolvido", db.TIPOS_ENVOLVIDO, placeholder="Todos")
            estados = c3.multiselect("Estado físico", db.ESTADOS_FISICOS, placeholder="Todos")
            sexos = c4.multiselect("Sexo", db.SEXOS, placeholder="Todos")
            c0, c5, c6 = st.columns([1, 2, 1], vertical_alignment="bottom")
            id_p = c0.number_input("Id do acidente", min_value=1, value=None, step=1, placeholder="todos",
                                   key="id_pessoas")
            idade_de, idade_ate = intervalo(c5, "Idade", 0, 110, "idade")
            buscar = c6.button("Buscar", type="primary", icon=":material/search:", width="stretch",
                               key="buscar_pessoas")
    filtros_p = {"data_ini": data_ini, "data_fim": data_fim, "uf": ufs_p, "tipo_envolvido": envolvidos,
                 "estado_fisico": estados, "sexo": sexos, "idade_min": idade_de, "idade_max": idade_ate,
                 "id_acidente": id_p}
    pessoas = resultado("res_pessoas", filtros_p, lambda f, lg: db.buscar_pessoas(f, None, lg), buscar)
    with cartao("lista_pessoas", "Pessoas encontradas",
                f"{inteiro(len(pessoas))} pessoa(s) · pedestres e testemunhas não têm veículo"):
        if pessoas.empty:
            st.info("Nenhuma pessoa encontrada com esses filtros.")
        else:
            tabela(formatada("res_pessoas", pessoas, lambda pessoas: pd.DataFrame({
                "Acidente": pessoas["id_acidente"].astype(str),
                "Data": pessoas["data"].map(data_br),
                "Município": municipio(pessoas["municipio"]) + " (" + pessoas["uf"] + ")",
                "Envolvido": pessoas["tipo_envolvido"],
                "Estado físico": pessoas["estado_fisico"],
                "Idade": pessoas["idade"].map(ano_ou_traco),
                "Sexo": pessoas["sexo"],
                "Veículo": pessoas["tipo_veiculo"].fillna("sem veículo")})), altura=480)

# =============================================================================
# VEÍCULOS
# =============================================================================
elif secao == "Veículos":
    tipos_v = opcoes(_catalogo("tipo_veiculo"))
    with cartao("filtro_veiculos", "Filtros"):
        with st.container():
            c1, c2 = st.columns(2)
            ids_tipo = c1.multiselect("Tipo de veículo", list(tipos_v), format_func=tipos_v.get,
                                      placeholder="Todos")
            marca = c2.text_input("Marca/modelo contém", placeholder="ex.: HONDA")
            c0, c3, c4 = st.columns([1, 2, 1], vertical_alignment="bottom")
            id_v = c0.number_input("Id do acidente", min_value=1, value=None, step=1, placeholder="todos",
                                   key="id_veiculos")
            ano_de, ano_ate = intervalo(c3, "Ano de fabricação", 1900, 2100, "ano")
            buscar = c4.button("Buscar", type="primary", icon=":material/search:", width="stretch",
                               key="buscar_veiculos")
    filtros_v = {"data_ini": data_ini, "data_fim": data_fim, "ids_tipo": ids_tipo, "marca": marca.strip(),
                 "ano_min": ano_de, "ano_max": ano_ate, "id_acidente": id_v}
    veiculos = resultado("res_veiculos", filtros_v, lambda f, lg: db.buscar_veiculos(f, None, lg), buscar)
    with cartao("lista_veiculos", "Veículos encontrados",
                f"{inteiro(len(veiculos))} veículo(s) · "
                "0 ocupantes = veículo sem pessoa registrada (ex.: semirreboque)"):
        if veiculos.empty:
            st.info("Nenhum veículo encontrado com esses filtros.")
        else:
            tabela(formatada("res_veiculos", veiculos, lambda veiculos: pd.DataFrame({
                "Acidente": veiculos["id_acidente"].astype(str),
                "Data": veiculos["data"].map(data_br),
                "Tipo": veiculos["tipo"],
                "Marca/modelo": veiculos["marca"].fillna("—"),
                "Ano": veiculos["ano_fabricacao"].map(ano_ou_traco),
                "Ocupantes": veiculos["ocupantes"].map(inteiro),
                "Óbitos": veiculos["obitos"].map(inteiro)})), altura=480)

# =============================================================================
# CAUSAS
# =============================================================================
else:
    causas_df = resultado("res_causas", {"data_ini": data_ini, "data_fim": data_fim},
                          lambda f, lg: db.resumo_causas(f["data_ini"], f["data_fim"], lg))
    with cartao("lista_causas", "Catálogo de causas",
                "as 70 causas e quantas vezes cada uma foi apontada nos acidentes do período"):
        tabela(pd.DataFrame({
            "Causa": causas_df["causa"],
            "Como causa principal": causas_df["como_principal"].map(inteiro),
            "Como causa secundária": causas_df["como_secundaria"].map(inteiro),
            "Total de acidentes": causas_df["total"].map(inteiro)}), altura=560)

