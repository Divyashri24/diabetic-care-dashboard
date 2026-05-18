import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime
import matplotlib.pyplot as plt

# Page setup
st.set_page_config(page_title="Diabetes Assistant", layout="centered")

st.title("💊 Diabetes Assistant")

# Database setup
conn = sqlite3.connect("diabetes.db", check_same_thread=False)
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS records (
    time TEXT,
    sugar REAL
)
""")
conn.commit()

# ---------------- STEP 1 ----------------
st.header("Step 1: Enter Details")

col1, col2 = st.columns(2)

with col1:
    sugar = st.number_input("Blood Sugar Level")

with col2:
    food_data = {
        "Rice": 45,
        "Chapati": 30,
        "Apple": 25,
        "Banana": 27,
        "Vegetables": 10,
        "Chicken": 0
    }
    food = st.selectbox("Food Consumed", list(food_data.keys()))
    carbs = food_data[food]

# ---------------- STEP 2 ----------------
st.header("Step 2: Analyze")

if st.button("Analyze"):

    # STATUS
    if sugar > 180:
        st.error("⚠️ High Sugar Level")
        st.write("Try eating vegetables or protein now.")
    elif sugar < 70:
        st.warning("⚠️ Low Sugar Level")
        st.write("Take juice, banana, or glucose.")
    else:
        st.success("✅ Normal Level")
        st.write("Maintain balanced diet.")

    # FOOD CHECK
    st.subheader("🍽️ Food Insight")
    st.write(f"Carbs in {food}: {carbs}g")

    if sugar > 180 and carbs > 30:
        st.error("⚠️ High sugar + high carbs → avoid this combination")
    elif sugar < 70 and carbs < 20:
        st.warning("⚠️ Low sugar + low carbs → increase intake")
    else:
        st.success("✅ Food choice is okay")

    # SAVE DATA
    c.execute("INSERT INTO records VALUES (?, ?)",
              (str(datetime.now()), sugar))
    conn.commit()

# ---------------- STEP 3 ----------------
st.header("Step 3: Your Progress")

c.execute("SELECT * FROM records")
rows = c.fetchall()

df = pd.DataFrame(rows, columns=["time", "sugar"])

if not df.empty:
    df["time"] = pd.to_datetime(df["time"])

    # SHOW TABLE
    st.write(df)

    # GRAPH
    fig, ax = plt.subplots()
    ax.plot(df["time"], df["sugar"], marker='o')

    # zones
    ax.axhspan(70, 140, alpha=0.2)
    ax.axhspan(180, 300, alpha=0.2)

    ax.set_xlabel("Time")
    ax.set_ylabel("Sugar Level")
    ax.set_title("Sugar Trend")

    st.pyplot(fig)

else:
    st.write("No data yet")

# ---------------- EXTRA ----------------
if st.button("Clear Data"):
    c.execute("DELETE FROM records")
    conn.commit()
    st.success("Data cleared!")
    