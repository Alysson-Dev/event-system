import streamlit as st
import requests
from datetime import datetime, time

API_URL = "http://localhost:8000"

if not st.session_state.get("token"):
    st.warning("🔒 Faça login na página inicial.")
    st.stop()

headers = {"Authorization": f"Bearer {st.session_state.token}"}

# Proteção admin
user = st.session_state.get("user", {})
if not user.get("is_admin"):
    st.error("🚫 Acesso restrito a administradores.")
    st.stop()

st.title("⚙️ Painel Administrativo")

tab1, tab2, tab3 = st.tabs(["➕ Criar Evento", "📋 Eventos", "🎫 Vendas / Check-in"])

with tab1:
    st.header("Novo Evento")
    title = st.text_input("Título")
    description = st.text_area("Descrição")
    location = st.text_input("Local")
    dt_date = st.date_input("Data")
    dt_time = st.time_input("Horário", value=time(19, 0))
    total_tickets = st.number_input("Total de Ingressos", min_value=1, step=1, value=100)
    price = st.number_input("Preço (R$)", min_value=0.0, step=1.0, value=50.0)

    if st.button("Criar Evento", use_container_width=True):
        dt = datetime.combine(dt_date, dt_time)
        payload = {
            "title": title,
            "description": description,
            "location": location,
            "date": dt.isoformat(),
            "total_tickets": int(total_tickets),
            "price": int(price * 100)
        }
        r = requests.post(f"{API_URL}/admin/events", json=payload, headers=headers, timeout=10)
        if r.status_code == 200:
            st.success("✅ Evento criado com sucesso!")
        else:
            st.error(r.json().get("detail", "Erro ao criar evento"))

with tab2:
    st.header("Eventos Cadastrados")
    try:
        r = requests.get(f"{API_URL}/events", headers=headers, timeout=10)
        if r.status_code == 200:
            for ev in r.json():
                c1, c2 = st.columns([4, 1])
                with c1:
                    st.write(f"**{ev['title']}** - {ev['date']} - R$ {ev['price']/100:.2f}")
                with c2:
                    if ev["is_active"] and st.button("Desativar", key=f"del_{ev['id']}"):
                        d = requests.delete(f"{API_URL}/admin/events/{ev['id']}", headers=headers, timeout=10)
                        if d.status_code == 200:
                            st.success("Desativado!")
                            st.rerun()
                st.divider()
    except Exception as e:
        st.error(f"Erro: {e}")

with tab3:
    st.header("Vendas")
    try:
        r = requests.get(f"{API_URL}/admin/tickets", headers=headers, timeout=10)
        if r.status_code == 200:
            tickets = r.json()
            if tickets:
                st.dataframe(tickets, use_container_width=True)
            else:
                st.info("Nenhuma venda registrada.")
        else:
            st.error("Erro ao carregar vendas.")
    except Exception as e:
        st.error(f"Erro: {e}")

    st.divider()
    st.subheader("🔍 Check-in")
    code = st.text_input("Código do Ingresso")
    if st.button("Confirmar Check-in", use_container_width=True):
        try:
            chk = requests.post(f"{API_URL}/admin/checkin/{code}", headers=headers, timeout=10)
            if chk.status_code == 200:
                st.success(chk.json().get("msg"))
            else:
                st.error(chk.json().get("detail", "Erro no check-in"))
        except Exception as e:
            st.error(f"Erro: {e}")
