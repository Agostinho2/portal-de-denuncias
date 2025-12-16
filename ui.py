import streamlit as st

TIPOS_CRIME = ["Roubo", "Agressão", "Vandalismo", "Homicídio", "Outros"]

ICONES = {
    "Roubo": ("glyphicon glyphicon-piggy-bank", "red"),
    "Agressão": ("glyphicon glyphicon-warning-sign", "orange"),
    "Vandalismo": ("glyphicon glyphicon-wrench", "purple"),
    "Homicídio": ("glyphicon glyphicon-fire", "black"),
    "Outros": ("glyphicon glyphicon-question-sign", "blue"),
}

def get_admin_credentials():
    username = st.secrets.get("admin", {}).get("username", "admin")
    password = st.secrets.get("admin", {}).get("password", "admin123")
    return username, password

def get_db_path():
    return st.secrets.get("database", {}).get("path", "denuncias.db")

def header(title: str, subtitle: str = ""):
    st.markdown(
        f"""
        <style>
        .small {{"font-size":0.9rem; color:#666;}}
        .pill {{display:inline-block;padding:.2rem .6rem;border-radius:999px;background:#eef;border:1px solid #dde;color:#334;margin-right:.4rem}}
        </style>
        """,
        unsafe_allow_html=True
    )
    st.title(title)
    if subtitle:
        st.markdown(f"<p class='small'>{subtitle}</p>", unsafe_allow_html=True)

def feedback(msg: str, tipo: str = "success"):
    if tipo == "success":
        st.success(msg, icon="✅")
    elif tipo == "warning":
        st.warning(msg, icon="⚠️")
    elif tipo == "error":
        st.error(msg, icon="❌")
    else:
        st.info(msg, icon="ℹ️")
