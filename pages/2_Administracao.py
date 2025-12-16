import streamlit as st
import pandas as pd
from db import init_db, list_denuncias, aprovar, rejeitar, excluir
from ui import header, get_admin_credentials, get_db_path, feedback


st.set_page_config(page_title="Administração", page_icon="🛡️", layout="wide")

db_path = get_db_path()
init_db(db_path)

def login():
    user_cfg, pass_cfg = get_admin_credentials()
    st.sidebar.subheader("Login do Administrador")
    u = st.sidebar.text_input("Usuário", value="", autocomplete="username")
    p = st.sidebar.text_input("Senha", value="", type="password", autocomplete="current-password")
    ok = st.sidebar.button("Entrar", use_container_width=True)
    if ok:
        if u == user_cfg and p == pass_cfg:
            st.session_state["auth"] = True
            st.rerun()
        else:
            st.sidebar.error("Credenciais inválidas.")
    return st.session_state.get("auth", False)

authed = login()
if not authed:
    header("Administração", "Acesso restrito.")
    st.info("Informe usuário e senha na barra lateral para continuar.")
    st.stop()

header("Administração", "Gerencie as denúncias pendentes, aprovadas e rejeitadas.")

aba = st.tabs(["⏳ Pendentes", "✅ Aprovadas", "🗑️ Rejeitadas"])


with aba[0]:
    pend = list_denuncias("pendente", db_path)
    dfp = pd.DataFrame(pend)
    
    st.subheader("Pendentes de aprovação")
    if dfp.empty:
        st.info("Nenhuma denúncia pendente.")
    else:
        st.dataframe(
            dfp[["id","tipo","data_hora","descricao","latitude","longitude"]],
            use_container_width=True, height=360
        )
        cols = st.columns(3)
        with cols[0]:
            id_sel = st.number_input("ID para aprovar/rejeitar", min_value=1, step=1)
        with cols[1]:
            if st.button("Aprovar", type="primary", use_container_width=True):
                aprovar(int(id_sel), db_path)
                feedback(f"Denúncia #{int(id_sel)} aprovada.", "success")
                st.rerun()
        with cols[2]:
            if st.button("Rejeitar", type="secondary", use_container_width=True):
                rejeitar(int(id_sel), db_path)
                feedback(f"Denúncia #{int(id_sel)} rejeitada.", "warning")
                st.rerun()

with aba[1]:
    apr = list_denuncias("aprovada", db_path)
    dfa = pd.DataFrame(apr)
    st.subheader("Aprovadas (visíveis no mapa público)")
    if dfa.empty:
        st.info("Nenhuma denúncia aprovada.")
    else:
        st.dataframe(
            dfa[["id","tipo","data_hora","descricao","latitude","longitude","criado_em"]],
            use_container_width=True, height=400
        )
        id_excluir = st.number_input("ID para excluir", min_value=1, step=1)
        if st.button("Excluir denúncia", use_container_width=True):
            sucesso = excluir(int(id_excluir), db_path)
            if sucesso:
                feedback(f"Denúncia #{int(id_excluir)} excluída com sucesso.", "success")
            else:
                st.warning(f"ID {int(id_excluir)} não encontrado.")
            st.rerun()

with aba[2]:
    rej = list_denuncias("rejeitada", db_path)
    dfr = pd.DataFrame(rej)
    st.subheader("Rejeitadas")
    if dfr.empty:
        st.info("Nenhuma denúncia rejeitada.")
    else:
        st.dataframe(
            dfr[["id","tipo","data_hora","descricao","latitude","longitude","criado_em"]],
            use_container_width=True, height=400
        )
        id_excluir = st.number_input("Inserir ID  para Excluir", min_value=1, step=1)
        if st.button("Excluir denúncias rejeitadas", use_container_width=None):
            sucesso = excluir(int(id_excluir), db_path)
            if sucesso:
                feedback(f"Denúncia #{int(id_excluir)} excluída com sucesso.", "success")
            else:
                st.warning(f"ID {int(id_excluir)} não encontrado.")
            st.rerun()
            