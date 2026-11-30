"""
paginas/insercao.py — CREATE: cadastro de um acidente completo.

Um acidente só faz sentido com suas partes: causas (com a principal),
eventos em ordem, traçados, veículos e pessoas. Por isso o formulário coleta
tudo e o db.inserir_acidente grava em UMA transação (tudo ou nada).
A classificação não é digitada: é calculada do estado físico das pessoas
(regra RN08), o que mantém o banco coerente.
"""

import mysql.connector
import streamlit as st

import db
from componentes import erro_mysql, opcoes
from visual import cabecalho, cartao


@st.cache_data(ttl=600, show_spinner=False)
def _catalogo(nome):
    return db.catalogo(nome)


@st.cache_data(ttl=600, show_spinner=False)
def _cidades(uf):
    return db.cidades_da_uf(uf)


cabecalho("Inserção de acidente",
          "Cadastro completo gravado numa única transação · novos acidentes recebem id a partir de 9.000.001")

# Versão do formulário: ao gravar com sucesso, incrementa e todos os campos voltam vazios.
if "versao_form" not in st.session_state:
    st.session_state.versao_form = 0
k = st.session_state.versao_form

# Resultado da última gravação: mostrado uma vez, depois do formulário ser limpo.
if "ultima_insercao" in st.session_state:
    novo_id = st.session_state.pop("ultima_insercao")
    st.toast(f"Acidente {novo_id} gravado com sucesso.", icon=":material/check_circle:", duration="long")
    st.success(f"Acidente **{novo_id}** gravado com sucesso. O formulário foi limpo para um novo cadastro; "
               "confira o acidente na tela Consulta, pelo id.", icon=":material/check_circle:")

log: list = []

# -----------------------------------------------------------------------------
# 1. Dados do acidente
# -----------------------------------------------------------------------------
with cartao("ins_dados", "1. Dados do acidente", "quando, onde e em que condições"):
    c1, c2, c3, c4 = st.columns(4)
    data_ac = c1.date_input("Data", value=None, format="DD/MM/YYYY", key=f"data{k}")
    hora_ac = c2.time_input("Horário", value=None, step=300, key=f"hora{k}")
    uf = c3.selectbox("UF", db.UFS, index=None, placeholder="Escolha", key=f"uf{k}")
    cidades = _cidades(uf) if uf else None
    mapa_cid = dict(zip(cidades["id"], cidades["nome"])) if uf else {}
    id_cidade = c4.selectbox("Município", list(mapa_cid), index=None, disabled=not uf,
                             placeholder="Escolha" if uf else "escolha a UF primeiro",
                             format_func=lambda i: mapa_cid[i].title(), key=f"cid{k}_{uf}")

    c5, c6, c7, c8 = st.columns(4)
    br = c5.number_input("BR (vazio = sem BR)", min_value=1, max_value=499, value=None, step=1,
                         placeholder="sem BR", key=f"br{k}")
    km = c6.number_input("km", min_value=0.0, max_value=2000.0, value=None, step=0.1, format="%.1f",
                         placeholder="—", key=f"km{k}", disabled=br is None)
    sentido = c7.selectbox("Sentido", db.SENTIDOS, index=None, placeholder="Escolha", key=f"sent{k}")
    tipo_pista = c8.selectbox("Tipo de pista", db.TIPOS_PISTA, index=None, placeholder="Escolha",
                              key=f"pista{k}")

    sugestao = (db.coordenadas_sugeridas(id_cidade, log) if id_cidade else None) or (None, None)
    c9, c10, c11, c12 = st.columns(4)
    uso_solo = c9.selectbox("Uso do solo", db.USOS_SOLO, index=None, placeholder="Escolha", key=f"solo{k}")
    # v2: condição e fase do dia são colunas com CHECK; as opções vêm das
    # listas fixas do db.py (iguais ao CHECK), sem consulta ao banco.
    condicao = c10.selectbox("Condição meteorológica", db.CONDICOES_METEOROLOGICAS, index=None,
                             placeholder="Escolha", key=f"cond{k}")
    fase = c11.selectbox("Fase do dia", db.FASES_DIA, index=None, placeholder="Escolha", key=f"fase{k}")
    with c12.popover("Coordenadas", icon=":material/location_on:", width="stretch"):
        st.caption("Preenchidas com o ponto médio dos acidentes já registrados no município escolhido.")
        latitude = st.number_input("Latitude", -34.0, 6.0, sugestao[0], format="%.6f",
                                   key=f"lat{k}_{id_cidade}")
        longitude = st.number_input("Longitude", -74.0, -28.0, sugestao[1], format="%.6f",
                                    key=f"lon{k}_{id_cidade}")

with cartao("ins_unidade", "Unidade da PRF responsável",
            "escolha superintendência → delegacia → UOP; o banco grava só a UOP"):
    u1, u2, u3 = st.columns(3)
    sups = opcoes(_catalogo("superintendencia"))
    id_sup = u1.selectbox("Superintendência", list(sups), index=None, placeholder="Escolha",
                          format_func=sups.get, key=f"sup{k}")
    dels = opcoes(db.delegacias_da_superintendencia(id_sup, log), "sigla") if id_sup else {}
    id_del = u2.selectbox("Delegacia", list(dels), index=None, disabled=not dels, placeholder="Escolha",
                          format_func=dels.get, key=f"del{k}")
    uops = opcoes(db.uops_da_delegacia(id_del, log), "sigla") if id_del else {}
    id_uop = u3.selectbox("UOP", list(uops), index=None, disabled=not uops, placeholder="Escolha",
                          format_func=uops.get, key=f"uop{k}")

# -----------------------------------------------------------------------------
# 2. Causas, eventos e traçado (atributos multivalorados) — em passos simples
# -----------------------------------------------------------------------------
causas = opcoes(_catalogo("causa"))
tipos = opcoes(_catalogo("tipo_acidente"))

with cartao("ins_causas", "2. Causas", "uma causa principal e, se houver, outras causas"):
    a1, a2 = st.columns(2)
    principal = a1.selectbox("Causa principal", list(causas), index=None, placeholder="Escolha a causa principal",
                             format_func=causas.get, key=f"princ{k}")
    outras = a2.multiselect("Outras causas (opcional)", [c for c in causas if c != principal],
                            format_func=causas.get, placeholder="Nenhuma", key=f"outras{k}")
causas_sel = ([principal] if principal is not None else []) + [c for c in outras if c != principal]

with cartao("ins_eventos", "Eventos do acidente",
            "o que aconteceu, na ordem; o mesmo tipo pode se repetir"):
    n_eventos = st.columns(4)[0].number_input("Quantos eventos?", min_value=1, max_value=8, value=1,
                                              step=1, key=f"neventos{k}")
    lista_tipos = []
    colunas = st.columns(4)
    for i in range(int(n_eventos)):
        escolha = colunas[i % 4].selectbox(f"{i + 1}º evento", list(tipos), index=None,
                                           placeholder="Escolha", format_func=tipos.get,
                                           key=f"evento{k}_{i}")
        if escolha is not None:
            lista_tipos.append(escolha)

with cartao("ins_tracado", "Traçado da via", "pode ter mais de um (ex.: Curva e Declive)"):
    # v2: traçado é lista fixa (igual ao CHECK de acidente_tracado), sem consulta ao banco
    tracados_sel = st.multiselect("Traçado", db.TRACADOS, placeholder="Escolha", key=f"trac{k}",
                                  label_visibility="collapsed")

# -----------------------------------------------------------------------------
# 3. Veículos e pessoas — um bloco de campos por item, sem tabela editável
# -----------------------------------------------------------------------------
tipos_veic = opcoes(_catalogo("tipo_veiculo"))
lista_tipos_veic = list(tipos_veic)

with cartao("ins_veiculos", "3. Veículos", "cada veículo ganha um rótulo (V1, V2…) usado nas pessoas"):
    n_veic = st.columns(4)[0].number_input("Quantos veículos?", min_value=0, max_value=10, value=1,
                                           step=1, key=f"nveic{k}")
    veiculos = []
    for i in range(int(n_veic)):
        rotulo = f"V{i + 1}"
        c0, c1, c2, c3 = st.columns([0.5, 2, 3, 1.3], vertical_alignment="bottom")
        c0.html(f'<span class="chip"><b>{rotulo}</b></span>')
        tipo = c1.selectbox("Tipo", lista_tipos_veic, index=None, placeholder="Escolha",
                            format_func=tipos_veic.get, key=f"vtipo{k}_{i}")
        marca = c2.text_input("Marca/modelo (opcional)", max_chars=40, placeholder="ex.: FIAT/ARGO 1.0",
                              key=f"vmarca{k}_{i}")
        ano = c3.number_input("Ano (opcional)", min_value=1900, max_value=2100, value=None, step=1,
                              placeholder="—", key=f"vano{k}_{i}")
        veiculos.append({"rotulo": rotulo, "id_tipo_veiculo": tipo, "marca": marca.strip() or None,
                         "ano_fabricacao": None if ano is None else int(ano)})
rotulos = [v["rotulo"] for v in veiculos]

with cartao("ins_pessoas", "Pessoas",
            "condutor e passageiro escolhem o veículo; pedestre, testemunha e cavaleiro ficam sem veículo"):
    n_pes = st.columns(4)[0].number_input("Quantas pessoas?", min_value=1, max_value=20, value=1,
                                          step=1, key=f"npes{k}")
    pessoas = []
    for i in range(int(n_pes)):
        c0, c1, c2, c3, c4, c5 = st.columns([0.5, 1.6, 1.3, 1.6, 1, 1.5], vertical_alignment="bottom")
        c0.html(f'<span class="chip"><b>P{i + 1}</b></span>')
        envolvido = c1.selectbox("Envolvido", db.TIPOS_ENVOLVIDO, index=None, placeholder="Escolha",
                                 key=f"penv{k}_{i}")
        com_veiculo = envolvido in db.ENVOLVIDOS_COM_VEICULO
        veiculo = c2.selectbox("Veículo", rotulos if com_veiculo else ["sem veículo"],
                               index=None if com_veiculo else 0,
                               placeholder="Escolha" if rotulos else "cadastre um veículo",
                               disabled=not com_veiculo,
                               key=f"pveic{k}_{i}_{envolvido}_{len(rotulos)}")   # muda se mudar a qtd. de veículos
        estado = c3.selectbox("Estado físico", db.ESTADOS_FISICOS, index=None, placeholder="Escolha",
                              key=f"pest{k}_{i}")
        idade = c4.number_input("Idade", min_value=0, max_value=110, value=None, step=1,
                                placeholder="—", key=f"pidade{k}_{i}")
        sexo = c5.selectbox("Sexo", db.SEXOS, index=None, placeholder="Escolha", key=f"psexo{k}_{i}")
        pessoas.append({"tipo_envolvido": envolvido, "veiculo": veiculo if com_veiculo else None,
                        "estado_fisico": estado, "idade": None if idade is None else int(idade),
                        "sexo": sexo})

# -----------------------------------------------------------------------------
# 4. Conferência e gravação
# -----------------------------------------------------------------------------
dados = {"data": data_ac, "horario": hora_ac, "br": br, "km": km if br else None,
         "sentido": sentido, "tipo_pista": tipo_pista, "uso_solo": uso_solo,
         "latitude": latitude, "longitude": longitude, "id_cidade": id_cidade,
         "condicao_meteorologica": condicao, "fase_dia": fase,
         # só a UOP vai para o banco; delegacia e superintendência vêm dela
         "id_uop": id_uop}

erros = db.validar_novo_acidente(dados, causas_sel, principal, lista_tipos, tracados_sel,
                                 veiculos, pessoas)
# campos obrigatórios ainda em branco (o banco também os recusaria: NOT NULL/CHECK)
vazios = [nome for nome, valor in [("data", data_ac), ("horário", hora_ac), ("UF", uf),
                                   ("município", id_cidade), ("sentido", sentido),
                                   ("tipo de pista", tipo_pista), ("uso do solo", uso_solo),
                                   ("condição meteorológica", condicao), ("fase do dia", fase),
                                   ("latitude", latitude), ("longitude", longitude)] if valor is None]
if br is not None and km is None:
    vazios.append("km")
if any(v["id_tipo_veiculo"] is None for v in veiculos):
    vazios.append("tipo de cada veículo")
if any(p_["tipo_envolvido"] is None or p_["estado_fisico"] is None or p_["sexo"] is None
       for p_ in pessoas):
    vazios.append("envolvido, estado físico e sexo de cada pessoa")
if any(p_["tipo_envolvido"] in db.ENVOLVIDOS_COM_VEICULO and p_["veiculo"] is None and rotulos
       for p_ in pessoas):
    vazios.append("veículo de cada condutor/passageiro")
    erros = [e for e in erros if "precisa estar em um veículo" not in e]
if vazios:
    erros.insert(0, "Preencha: " + ", ".join(vazios) + ".")
# mensagens no vocabulário desta tela (as regras continuam as do db.py)
if principal is None:
    erros = [e for e in erros if not e.startswith(("Informe ao menos uma causa", "Marque exatamente"))]
    erros.insert(0, "Escolha a causa principal.")
if not lista_tipos:
    erros = [e for e in erros if not e.startswith("Informe ao menos um tipo")]
    erros.insert(1 if principal is None else 0, "Escolha o 1º evento do acidente.")
elif len(lista_tipos) < int(n_eventos):
    erros.append(f"Escolha todos os {int(n_eventos)} eventos (ou diminua a quantidade).")

with cartao("ins_conferencia", "4. Conferência"):
    st.html(f'<span class="chip">Classificação calculada: <b>{db.classificacao_calculada(pessoas)}</b></span>'
            f'<span class="chip">{len(causas_sel)} causa(s)</span>'
            f'<span class="chip">{len(lista_tipos)} evento(s)</span>'
            f'<span class="chip">{len(tracados_sel)} traçado(s)</span>'
            f'<span class="chip">{len(veiculos)} veículo(s)</span>'
            f'<span class="chip">{len(pessoas)} pessoa(s)</span>')
    st.caption("A classificação segue o estado físico mais grave (regra RN08, garantida também pela "
               "trigger do banco).")
    for e in erros:
        st.warning(e, icon=":material/warning:")
    gravar = st.button("Gravar acidente", type="primary", disabled=bool(erros), icon=":material/save:")

if gravar:
    log_transacao: list = []                       # só os comandos da transação
    try:
        novo_id = db.inserir_acidente(dados, causas_sel, principal, lista_tipos, tracados_sel,
                                      veiculos, pessoas, log_transacao)
        st.session_state.ultima_insercao = novo_id
        st.session_state.versao_form += 1          # limpa o formulário (todos os campos vazios)
        st.rerun()
    except mysql.connector.Error as erro:
        log.extend(log_transacao)
        erro_mysql(erro)
        st.caption("A transação foi desfeita (ROLLBACK): nada foi gravado.")

