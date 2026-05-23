import streamlit as st
import requests

API_URL = "http://localhost:8000"

if not st.session_state.get("token"):
    st.warning("🔒 Faça login na página inicial.")
    st.stop()

headers = {"Authorization": f"Bearer {st.session_state.token}"}

st.title("🎟️ Meus Ingressos")

try:
    r = requests.get(f"{API_URL}/my-tickets", headers=headers, timeout=10)
    if r.status_code == 200:
        tickets = r.json()
        if not tickets:
            st.info("Você ainda não comprou ingressos.")
        else:
            for t in tickets:
                with st.container(border=True):
                    st.subheader(t["event"]["title"])
                    st.code(t["ticket_code"], language="text")
                    st.write(f"📅 Evento: {t['event']['date']}")
                    st.write(f"🛒 Comprado em: {t['purchased_at']}")
                    if t["checked_in"]:
                        st.success("✅ Check-in realizado")
                    else:
                        st.info("⏳ Aguardando check-in no dia do evento")
    else:
        st.error("Erro ao carregar ingressos.")
except Exception as e:
    st.error(f"Erro: {e}")
