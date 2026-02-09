import streamlit as st

st.title("Cloud Shop")
st.write("Cloud Shop - Docker + kind + Kubernetes 🚀")

name = st.text_input("Enter your name:")
if name:
    st.success(f"Welcome {name}!")
