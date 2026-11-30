"""
visual.py — aparência comum das telas (cartões, cabeçalho, números de capa,
tabelas e formatação no padrão brasileiro).

As cores usam light-dark(<claro>, <escuro>): o CSS segue o tema ativo na hora,
inclusive quando ele é trocado pelo menu ⋮ → Settings, sem depender do Python.
  claro: fundo cinza-claro, cartões brancos, números e barras em preto
  escuro: fundo quase preto, cartões cinza-escuro, números e barras em branco
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

CSS = """
<style>
  /* sem o aviso "Press Enter to apply" que o Streamlit põe dentro dos campos */
  [data-testid="InputInstructions"] { display: none !important; }
  h1 { letter-spacing: -0.04em; font-weight: 600 !important; }
  .sub-pagina { font-size:14px; margin:-8px 0 8px 0; color: light-dark(#737373, #a1a1a1); }

  div[class*="st-key-cartao"] {
    background: light-dark(#ffffff, #171717);
    border: 1px solid light-dark(#e5e5e5, #2a2a2a) !important; border-radius: 24px !important;
    box-shadow: light-dark(0 1px 3px rgba(0,0,0,.08), 0 0 0 1px rgba(255,255,255,.04));
    padding: 20px !important;
  }
  .cab { display:flex; align-items:center; gap:8px; margin-bottom:2px; }
  .cab h3 { font-size:18px; font-weight:600; margin:0; letter-spacing:-0.01em;
            color: light-dark(#0a0a0a, #fafafa); }
  .selo { font-size:12px; font-weight:600; border-radius:18px; padding:2px 8px;
          background: light-dark(#efefef, #262626); color: light-dark(#0a0a0a, #fafafa); }
  .sub { font-size:14px; margin:0 0 4px 0; color: light-dark(#737373, #a1a1a1); }
  .kpi-rot { font-size:13px; font-weight:500; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;
             color: light-dark(#737373, #a1a1a1); }
  .kpi-val { font-size:30px; font-weight:600; letter-spacing:-0.025em; line-height:1.2;
             color: light-dark(#0a0a0a, #fafafa); }
  .heroi-val { font-size:44px; font-weight:600; letter-spacing:-0.05em; line-height:1.1;
               color: light-dark(#0a0a0a, #fafafa); }
  .heroi-rot { font-size:14px; color: light-dark(#737373, #a1a1a1); }
  .linha-info { font-size:15px; line-height:1.7; color: light-dark(#0a0a0a, #fafafa); }
  .linha-info b { font-weight:600; }
  .chip { display:inline-block; font-size:13px; font-weight:500; border-radius:18px; padding:3px 10px;
          margin:0 6px 6px 0; background: light-dark(#efefef, #262626); color: light-dark(#0a0a0a, #fafafa); }

  /* gráficos (SVG do Vega): cada camada pelo nome dado no Altair */
  g[class*="barra_marks"] path, g[class*="celula_marks"] path
      { fill: light-dark(#171717, #f5f5f5) !important; }
  g[class*="linha_marks"] path { stroke: light-dark(#171717, #f5f5f5) !important; }
  g[class*="ponto_marks"] path { fill: light-dark(#171717, #f5f5f5) !important;
                                 stroke: light-dark(#171717, #f5f5f5) !important; }
  g[class*="valor_marks"] text { fill: light-dark(#0a0a0a, #fafafa) !important; }
  g[class*="rotulo_marks"] text { fill: light-dark(#0a0a0a, #fafafa) !important; }
  g[class*="txtforte_marks"] text { fill: light-dark(#ffffff, #0a0a0a) !important; }
  g[class*="txtfraco_marks"] text { fill: light-dark(#0a0a0a, #fafafa) !important; }
  g.role-axis-label text { fill: light-dark(#0a0a0a, #e5e5e5) !important; }
  g.role-axis-title text { fill: light-dark(#737373, #a1a1a1) !important; }
  g.role-axis-grid path, g.role-axis-grid line { stroke: light-dark(#ececec, #262626) !important; }
</style>
"""


def aplicar_estilo():
    """Chamado uma vez pelo app.py, antes de cada tela."""
    st.html(CSS)


def cabecalho(titulo: str, subtitulo: str = ""):
    """Título da tela (sem o ícone de link do Streamlit) e uma linha de apoio."""
    st.title(titulo, anchor=False)
    if subtitulo:
        st.html(f'<p class="sub-pagina">{subtitulo}</p>')


def cartao(chave: str, titulo: str = "", subtitulo: str = "", selo: str = ""):
    """Cartão (container com borda) com título, selo opcional (ex.: Q02) e subtítulo."""
    c = st.container(border=True, key=f"cartao_{chave}")
    if titulo:
        etiqueta = f'<span class="selo">{selo}</span>' if selo else ""
        c.html(f'<div class="cab"><h3>{titulo}</h3>{etiqueta}</div>'
               + (f'<p class="sub">{subtitulo}</p>' if subtitulo else ""))
    return c


def numeros_de_capa(itens: list[tuple[str, str]], prefixo: str):
    """Fileira de cartões pequenos com rótulo e número (ex.: Acidentes · 73.157)."""
    for i, (col, (rotulo, valor)) in enumerate(zip(st.columns(len(itens)), itens)):
        col.container(border=True, key=f"cartao_{prefixo}_{i}").html(
            f'<div class="kpi-rot">{rotulo}</div><div class="kpi-val">{valor}</div>')


# -----------------------------------------------------------------------------
# Formatação no padrão brasileiro
# -----------------------------------------------------------------------------
def inteiro(n) -> str:
    return "—" if n is None or pd.isna(n) else f"{int(round(float(n))):,}".replace(",", ".")


def decimal(x, casas: int = 1) -> str:
    if x is None or pd.isna(x):
        return "—"
    return f"{float(x):,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def data_br(v) -> str:
    return "—" if v is None or pd.isna(v) else pd.to_datetime(v).strftime("%d/%m/%Y")


def hora(v) -> str:
    """TIME do MySQL chega como Timedelta → 'HH:MM'."""
    if v is None or (not isinstance(v, str) and pd.isna(v)):
        return "—"
    if hasattr(v, "total_seconds"):
        s = int(v.total_seconds())
        return f"{s // 3600:02d}:{s % 3600 // 60:02d}"
    return str(v)[:5]


def municipio(serie: pd.Series) -> pd.Series:
    """'DUQUE DE CAXIAS' → 'Duque de Caxias' (a PRF grava em maiúsculas, sem acento)."""
    minusculas = {"De", "Da", "Do", "Dos", "Das", "E", "D'"}
    return serie.astype(str).str.title().map(
        lambda n: " ".join(p.lower() if p in minusculas and i else p for i, p in enumerate(n.split())))


def tabela(df: pd.DataFrame, altura: int | None = None, **kwargs):
    """DataFrame já formatado em texto; colunas numéricas alinhadas à direita.
    Altura: cabe o conteúdo (até `altura`, quando informada)."""
    config = {c: st.column_config.TextColumn(c, alignment="right")
              for c in df.columns
              if len(df) and df[c].head(300).astype(str).str.match(r"^[\d.,%—-]+$").all()}   # amostra basta
    alto = min(altura or 10_000, 36 * (len(df) + 1) + 4)
    return st.dataframe(df, hide_index=True, width="stretch", column_config=config, height=alto, **kwargs)
