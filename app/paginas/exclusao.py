"""
paginas/exclusao.py — DELETE: exclusão FÍSICA de um acidente e de todos os
seus dependentes (pessoas, veículos, causas, tipos e traçados) numa única
transação, com pré-visualização e dupla confirmação.

Trava de segurança: por padrão só podem ser excluídos acidentes criados pelo
próprio sistema (id >= 9.000.001). Apagar um registro original da PRF exige
marcar uma confirmação extra.
"""

import mysql.connector
import pandas as pd
import streamlit as st

import db
from componentes import erro_mysql
from visual import cabecalho, cartao, data_br, hora, inteiro, municipio, tabela

# nomes da pré-visualização (resumo_exclusao) e do retorno da procedure (tabelas)
ROTULOS = {"acidente": "acidente", "pessoas": "pessoa(s)", "veiculos": "veículo(s)",
           "causas": "causa(s)", "tipos": "evento(s)", "tracados": "traçado(s)",
           "pessoa": "pessoa(s)", "veiculo": "veículo(s)", "causa_acidente": "causa(s)",
           "acidente_tipo": "evento(s)", "acidente_tracado": "traçado(s)"}


def chips(contagens: dict) -> str:
    return "".join(f'<span class="chip"><b>{inteiro(n)}</b> {ROTULOS.get(t, t)}</span>'
                   for t, n in contagens.items())


cabecalho("Exclusão de acidente",
          "Apaga o acidente e tudo que depende dele numa única transação")

log: list = []

# Resultado da última exclusão (mostrado após o rerun).
if "ultima_exclusao" in st.session_state:
    id_exc, removidas, log_exc = st.session_state.pop("ultima_exclusao")
    st.success(f"Acidente **{id_exc}** excluído (COMMIT).", icon=":material/check_circle:")
    st.html(f'<div class="sub">Linhas removidas:</div>{chips(removidas)}')

# -----------------------------------------------------------------------------
# 1. Escolha
# -----------------------------------------------------------------------------
with cartao("exc_escolha", "1. Escolha o acidente",
            "clique numa linha dos cadastrados pelo sistema ou digite o id de qualquer acidente"):
    sistema = db.acidentes_do_sistema(log)
    id_tabela = None
    if sistema.empty:
        st.caption("Nenhum acidente cadastrado pelo sistema no momento.")
    else:
        vista = pd.DataFrame({
            "Id": sistema["id"].astype(str),
            "Data": sistema["data"].map(data_br),
            "Hora": sistema["horario"].map(hora),
            "Município": municipio(sistema["municipio"]) + "/" + sistema["uf"],
            "Classificação": sistema["classificacao"],
            "Pessoas": sistema["pessoas"].map(inteiro),
        })
        escolha = tabela(vista, altura=220, on_select="rerun", selection_mode="single-row",
                         key="exc_tabela")
        linhas = escolha.selection.rows if escolha else []
        if linhas:
            id_tabela = int(sistema["id"].iloc[linhas[0]])
    # a chave muda a cada exclusão: o campo volta vazio depois de apagar
    digitado = st.columns([1, 2])[0].number_input("Id do acidente", min_value=1, step=1, value=None,
                               placeholder="ex.: 9000001 (ou clique numa linha acima)",
                               key=f"exc_id{st.session_state.get('exc_versao', 0)}")

id_alvo = int(digitado) if digitado else id_tabela

# -----------------------------------------------------------------------------
# 2. Conferência e 3. Confirmação
# -----------------------------------------------------------------------------
if id_alvo:
    resumo = db.resumo_exclusao(id_alvo, log)
    if resumo["acidente"] == 0:
        st.warning(f"O acidente {id_alvo} não existe.", icon=":material/search_off:")
    else:
        ficha = db.consultar("SELECT id, data, horario, municipio, uf, classificacao, causa_principal "
                             "FROM vw_acidente_detalhe WHERE id = %s", (id_alvo,), log).iloc[0]
        local = municipio(pd.Series([ficha["municipio"]])).iloc[0] + "/" + ficha["uf"]
        with cartao("exc_confere", "2. Confira", "pré-visualização: nada foi alterado ainda"):
            st.html(f'<div class="linha-info"><b>Acidente {id_alvo}</b> · {data_br(ficha["data"])} às '
                    f'{hora(ficha["horario"])} · {local} · {ficha["classificacao"]}<br>'
                    f'Causa principal: {ficha["causa_principal"] or "—"}</div>')
            st.html(f'<div class="sub" style="margin-top:10px">Será apagado:</div>{chips(resumo)}')

        original_prf = id_alvo < db.ID_INICIAL_SISTEMA
        with cartao("exc_confirma", "3. Confirme"):
            liberado = True
            if original_prf:
                st.error("Este é um registro ORIGINAL da PRF (importado do CSV).", icon=":material/lock:")
                liberado = st.checkbox("Entendo que estou apagando um registro original da PRF.")
            c1, c2 = st.columns([2, 1], vertical_alignment="bottom")
            confirmacao = c1.text_input("Para confirmar, digite o id do acidente", key=f"conf{id_alvo}",
                                        placeholder=str(id_alvo))
            pode = liberado and confirmacao.strip() == str(id_alvo)
            apagar = c2.button("Excluir definitivamente", type="primary", disabled=not pode,
                               icon=":material/delete_forever:", width="stretch")

        if apagar:
            log_transacao: list = []               # só a transação + a releitura
            try:
                # v2: CALL sp_excluir_acidente — a transação e a trava da PRF estão no banco
                removidas = db.excluir_acidente(id_alvo, log_transacao,
                                                permitir_prf=original_prf and liberado)
                # Prova de persistência: relê o banco depois do COMMIT.
                depois = db.resumo_exclusao(id_alvo, log_transacao)
                assert sum(depois.values()) == 0
                st.session_state.ultima_exclusao = (id_alvo, removidas, log_transacao)
                st.session_state.exc_versao = st.session_state.get("exc_versao", 0) + 1
                st.session_state.pop("exc_tabela", None)       # limpa a linha marcada
                st.rerun()
            except mysql.connector.Error as erro:
                log.extend(log_transacao)
                erro_mysql(erro)
                st.caption("A transação foi desfeita (ROLLBACK): nada foi apagado.")

