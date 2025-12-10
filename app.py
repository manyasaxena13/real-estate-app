import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="Real Estate Investment App", layout="wide")

# ----------------------------------------
# Load cleaned dataset
# ----------------------------------------
@st.cache_data
def load_data():
    url = "https://drive.google.com/uc?export=download&id=13DUcIdwdCMgJyEVk1xgTAjsTXDFAddMi"
    return pd.read_csv(url)

    


df = load_data()


# ----------------------------------------
# APP TITLE
# ----------------------------------------
st.title("🏡 Real Estate Investment Decision App")
st.write("Analyze properties and check whether they are a good investment.")

# ----------------------------------------
# SIDEBAR FILTERS
# ----------------------------------------
st.sidebar.header("🔍 Filter Properties")

# State filter
state = st.sidebar.selectbox("Select State", ["All"] + sorted(df["State"].unique()))

# City filter updates based on State
city_list = ["All"]
if state != "All":
    city_list = ["All"] + sorted(df[df["State"] == state]["City"].unique())
city = st.sidebar.selectbox("Select City", city_list)

# Price filter
min_price, max_price = st.sidebar.slider(
    "Price Range (Lakhs)",
    float(df["Price_in_Lakhs"].min()),
    float(df["Price_in_Lakhs"].max()),
    (float(df["Price_in_Lakhs"].min()), float(df["Price_in_Lakhs"].max()))
)

# BHK filter
bhk_options = sorted(df["BHK"].unique())
bhk = st.sidebar.multiselect("Select BHK", bhk_options, default=bhk_options)

# ----------------------------------------
# APPLY FILTERS
# ----------------------------------------
filtered_df = df[
    (df["Price_in_Lakhs"] >= min_price) &
    (df["Price_in_Lakhs"] <= max_price) &
    (df["BHK"].isin(bhk))
]

if state != "All":
    filtered_df = filtered_df[filtered_df["State"] == state]

if city != "All":
    filtered_df = filtered_df[filtered_df["City"] == city]

# ----------------------------------------
# KPIs SECTION
# ----------------------------------------
st.subheader("📊 Key Metrics")

col1, col2, col3 = st.columns(3)
col1.metric("Total Properties", len(filtered_df))
col2.metric("Median Price (Lakhs)", round(filtered_df["Price_in_Lakhs"].median(), 2))
col3.metric("Good Investment %", str(round(filtered_df["Good_Investment"].mean() * 100, 2)) + "%")

# ----------------------------------------
# SHOW FILTERED DATA
# ----------------------------------------
st.subheader("📂 Filtered Properties")
st.dataframe(filtered_df.head(50))

# ----------------------------------------
# SINGLE PROPERTY ANALYSIS (SIDEBAR FORM)
# ----------------------------------------
st.sidebar.header("🏠 Single Property Investment Check")

with st.sidebar.form("check_form"):
    s_city = st.selectbox("City", sorted(df["City"].unique()))
    s_size = st.number_input("Size (SqFt)", min_value=100, value=1000)
    s_price = st.number_input("Price (Lakhs)", min_value=1.0, value=50.0)
    s_bhk = st.selectbox("BHK", sorted(df["BHK"].unique()))

    submit = st.form_submit_button("Check Investment")

# ----------------------------------------
# RULE-BASED ANALYSIS OUTPUT
# ----------------------------------------
if submit:
    st.subheader("📌 Investment Analysis (Rule-Based)")

    # Compute price per sqft
    computed_pps = (s_price * 100000) / s_size

    # City median PPS
    city_median_pps = df[df["City"] == s_city]["Computed_Price_per_SqFt"].median()

    # Affordability
    is_affordable = computed_pps <= city_median_pps

    # Appreciation calculation
    r = 0.08
    future_price = s_price * ((1 + r) ** 5)
    appreciation = (future_price / s_price) - 1

    # Final decision (same rules as your preprocessing)
    good_invest = (appreciation > 0.40) and (is_affordable)

    st.write(f"**Computed Price per SqFt:** {round(computed_pps, 2)}")
    st.write(f"**City Median Price per SqFt:** {round(city_median_pps, 2)}")
    st.write(f"**Estimated Price in 5 Years:** {round(future_price, 2)} Lakhs")
    st.write(f"**Appreciation:** {round(appreciation * 100, 2)}%")
    st.write(f"**Affordable vs City:** {'Yes' if is_affordable else 'No'}")

    if good_invest:
        st.success("🏆 This property is a GOOD INVESTMENT!")
    else:
        st.error("⚠️ This property is NOT a good investment.")
