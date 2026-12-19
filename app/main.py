import streamlit as st
from db import init_db, get_connection

init_db()

st.title("🚑 Crambulance")
st.write("Emergency care for crammers.")

# 临时检查：看看两张表有没有建出来
conn = get_connection()
tables = conn.execute(
    "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
).fetchall()
conn.close()
st.write("Tables:", [t["name"] for t in tables])