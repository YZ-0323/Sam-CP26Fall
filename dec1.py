import streamlit as st

s = st.text_input("enter a text")

p = st.text_area("enter another text")

st.write(s)
st.write(p)
