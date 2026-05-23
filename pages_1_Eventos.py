import streamlit as st
import requests

API_URL = "http://localhost:8000"

if not st.session_state.get("token"):
    st.warning("🔒 Faça login na página inicial para ver os eventos.")
    st.stop()

headers = {"Authorization": f"Bearer {st.session_state.token}"}

st.title("📅 Eventos Disponíveis")

try:
    r = requests.get(f"{API_URL}/events", headers=headers, timeout=10)
    if r.status_code == 200:
        events = r.json()
        if not events:
            st.info("Nenhum evento disponível.")
        else:
            cols = st.columns(2)
            for idx, event in enumerate(events):
                with cols[idx % 2]:
                    with st.container(border=True):
                        st.subheader(event["title"])
                        st.write(event["description"] or "Sem descrição")
                        st.caption(f"📍 {event['location']} | 📅 {event['date']}")
                        st.write(f"💰 Preço: R$ {event['price']/100:.2f}")
                        st.write(f"🎟️ Disponíveis: **{event['available_tickets']}**")

                        if event["available_tickets"] > 0:
                            if st.button("Comprar Ingresso", key=f"buy_{event['id']}", use_container_width=True):
                                buy = requests.post(
                                    f"{API_URL}/tickets/buy?event_id={event['id']}",
                                    headers=headers,
                                    timeout=10
                                )
                                if buy.status_code == 200:
                                    st.success("🎉 " + buy.json().get("msg", "Comprado!"))
                                    st.balloons()
                                    st.rerun()
                                else:
                                    st.error(buy.json().get("detail", "Erro na compra"))
                        else:
                            st.error("ESGOTADO")
    else:
        st.error("Erro ao carregar eventos.")
except Exception as e:
    st.error(f"Erro de conexão: {e}")
