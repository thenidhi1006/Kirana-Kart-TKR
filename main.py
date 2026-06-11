import streamlit as st
import pandas as pd

st.set_page_config(page_title="KiranaSmart", layout="centered")

st.title("🛒 KiranaSmart")
st.caption("Hyperlocal Grocery Price & Trust Comparator")

st.markdown("---")

# Sample Data
data = {
    "Shop": [
        "Kirana – Ramesh",
        "Kirana – Suresh",
        "Blinkit Warehouse",
        "Zepto Warehouse"
    ],
    "Rice Price (₹/kg)": [52, 55, 62, 60],
    "Milk Price (₹/L)": [27, 28, 34, 32],
    "Delivery Time (mins)": [15, 18, 10, 12],
    "Quality Rating": [4.7, 4.5, 4.2, 4.1],
    "Type": ["Kirana", "Kirana", "Warehouse", "Warehouse"]
}

df = pd.DataFrame(data)

# Product Selection
product = st.selectbox("🧺 Select Product", ["Rice Price (₹/kg)", "Milk Price (₹/L)"])

# Normalize values for scoring
df["Price Score"] = df[product].max() - df[product]
df["Delivery Score"] = df["Delivery Time (mins)"].max() - df["Delivery Time (mins)"]
df["Quality Score"] = df["Quality Rating"]

# Smart Score Calculation
df["Smart Score"] = (
    df["Price Score"] * 0.5 +
    df["Delivery Score"] * 0.3 +
    df["Quality Score"] * 0.2
)

st.subheader("📊 Comparison Table")
st.dataframe(
    df[["Shop", product, "Delivery Time (mins)", "Quality Rating", "Smart Score"]]
)

# Best Choice
best = df.loc[df["Smart Score"].idxmax()]

st.markdown("---")
st.success(
    f"🏆 Best Choice: **{best['Shop']}**\n\n"
    f"💰 Price: ₹{best[product]}\n"
    f"🚴 Delivery Time: {best['Delivery Time (mins)']} mins\n"
    f"⭐ Rating: {best['Quality Rating']}\n"
    f"📊 Smart Score: {round(best['Smart Score'], 2)}"
)

st.info("Warehouse prices are shown as benchmarks to ensure transparency and fair pricing.")

st.markdown("---")
st.caption("Future Scope: Live shop onboarding • GPS-based shop discovery • AI review analysis")
