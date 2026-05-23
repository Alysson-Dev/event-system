import streamlit as st
import requests

st.set_page_config(page_title="Sistema de Eventos", layout="wide")

API_URL = "http://localhost:8000"

# Inicializa session
if "token" not in st.session_state:
    st.session_state.token = None
if "user" not in st.session_state:
    st.session_state.user = None

# Sidebar Login
st.sidebar.title("🔐 Acesso")

if st.session_state.token:
    email = st.session_state.user.get("email", "Usuário") if st.session_state.user else "Usuário"
    st.sidebar.success(f"Logado: {email}")
    if st.sidebar.button("Sair", use_container_width=True):
        st.session_state.token = None
        st.session_state.user = None
        st.rerun()
else:
    st.sidebar.info("Faça login para usar o sistema")
    token = st.sidebar.text_input("Cole seu JWT Token:", type="password")
    if st.sidebar.button("Entrar", use_container_width=True):
        if token:
            try:
                r = requests.get(f"{API_URL}/me", headers={"Authorization": f"Bearer {token}"}, timeout=5)
                if r.status_code == 200:
                    st.session_state.token = token
                    st.session_state.user = r.json()
                    st.sidebar.success("Login OK!")
                    st.rerun()
                else:
                    st.sidebar.error("Token inválido")
            except Exception as e:
                st.sidebar.error(f"Erro: {e}")
        else:
            st.sidebar.warning("Cole um token")

# Página inicial
st.title("🎉 Sistema de Gestão de Eventos e Ingressos")
st.write("Navegue pelas páginas no menu lateral.")
st.info("💡 **Dica:** Para testar sem Auth0, adicione um usuário manual no banco SQLite com `is_admin = 1` e gere um token temporário no Postman.**")
