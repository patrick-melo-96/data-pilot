import plotly.express as px
import streamlit as st

from agent import ask_agent
from data_prep import load_clean_data
import metrics

st.set_page_config(page_title="Data Pilot", layout="wide")
st.title("Data Pilot")

df = load_clean_data()
menu = st.sidebar.radio("Menu", ["Painel", "Chat com IA"])

if menu == "Painel":
    categorias = ["Todas"] + sorted(df["categoria"].dropna().unique().tolist())
    categoria_sel = st.selectbox("Filtrar por categoria", categorias)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Receita Total", f"R$ {metrics.receita_total(df, categoria_sel):,.2f}")
    col2.metric("Pedidos", metrics.total_pedidos(df, categoria_sel))
    col3.metric("Ticket Médio", f"R$ {metrics.ticket_medio(df, categoria_sel):,.2f}")
    col4.metric("Taxa de Cancelamento", f"{metrics.taxa_cancelamento(df, categoria_sel):.2f}%")

    st.subheader("Receita por Mês")
    mensal = metrics.receita_mensal(df, categoria_sel)
    if not mensal.empty:
        fig = px.bar(mensal, x="mes", y="receita", labels={"mes": "Mês", "receita": "Receita (R$)"})
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Nenhum pedido concluído encontrado para esta categoria.")

else:
    st.subheader("Conversa com os Dados")
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for m in st.session_state.messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    if prompt := st.chat_input("Pergunte sobre receita, pedidos, ticket médio, clientes ou cancelamentos..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Consultando métricas..."):
                answer, tools_used = ask_agent(prompt, df)
            st.markdown(answer)
            if tools_used:
                with st.expander("Ferramentas chamadas"):
                    st.json(tools_used)
        st.session_state.messages.append({"role": "assistant", "content": answer})
