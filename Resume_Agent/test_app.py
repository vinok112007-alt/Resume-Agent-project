import streamlit as st

st.title("AI Resume Agent")
st.header("Welcome!")
st.write("Your Streamlit application is working.")

name = st.text_input("Enter your name")

if st.button("Submit"):
    st.success("Welcome " + name)