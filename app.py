import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="Marketing Funnel Dashboard", layout="wide")

st.title("📊 Marketing Funnel & Conversion Performance Dashboard")

# Load Data
@st.cache_data
def load_data():
    return pd.read_csv("digital_marketing.csv")

df = load_data()

# Sidebar Filter
st.sidebar.header("Filters")
channel_filter = st.sidebar.multiselect(
    "Select Campaign Channel",
    options=df["CampaignChannel"].unique(),
    default=df["CampaignChannel"].unique()
)

df = df[df["CampaignChannel"].isin(channel_filter)]

# ---------------- KPI SECTION ---------------- #
st.subheader("🔹 Key Performance Indicators")

total_users = len(df)
converted_users = df["Conversion"].sum()
conversion_rate = (converted_users / total_users) * 100
total_ad_spend = df["AdSpend"].sum()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Users", total_users)
col2.metric("Converted Users", int(converted_users))
col3.metric("Conversion Rate (%)", f"{conversion_rate:.2f}%")
col4.metric("Total Ad Spend", f"${total_ad_spend:,.0f}")

# ---------------- FUNNEL SECTION ---------------- #
st.subheader("🔹 Marketing Funnel")

website_visitors = len(df[df["WebsiteVisits"] > 0])
engaged_users = len(df[
    (df["PagesPerVisit"] > 2) |
    (df["TimeOnSite"] > df["TimeOnSite"].median())
])

funnel_data = pd.DataFrame({
    "Stage": ["Total Users", "Website Visitors", "Engaged Users", "Converted"],
    "Users": [total_users, website_visitors, engaged_users, converted_users]
})

fig1, ax1 = plt.subplots()
ax1.plot(funnel_data["Stage"], funnel_data["Users"], marker='o')
ax1.set_title("Funnel Drop-Off")
ax1.set_ylabel("Users")
plt.xticks(rotation=45)
st.pyplot(fig1)

# ---------------- CHANNEL PERFORMANCE ---------------- #
st.subheader("🔹 Channel Performance")

channel_summary = df.groupby("CampaignChannel").agg({
    "CustomerID": "count",
    "Conversion": "sum",
    "AdSpend": "sum"
}).reset_index()

channel_summary.rename(columns={"CustomerID": "Total_Users"}, inplace=True)

channel_summary["Conversion Rate (%)"] = (
    channel_summary["Conversion"] / channel_summary["Total_Users"] * 100
)

channel_summary["Cost per Conversion"] = (
    channel_summary["AdSpend"] / channel_summary["Conversion"]
)

st.dataframe(channel_summary)

fig2, ax2 = plt.subplots()
ax2.bar(channel_summary["CampaignChannel"],
        channel_summary["Conversion Rate (%)"])
ax2.set_title("Conversion Rate by Channel")
ax2.set_ylabel("Conversion Rate (%)")
plt.xticks(rotation=45)
st.pyplot(fig2)

# ---------------- ENGAGEMENT INSIGHTS ---------------- #
st.subheader("🔹 Engagement vs Conversion")

engagement_data = df.groupby("Conversion").agg({
    "PagesPerVisit": "mean",
    "TimeOnSite": "mean",
    "EmailClicks": "mean"
}).reset_index()

st.dataframe(engagement_data)

st.success("Dashboard Loaded Successfully 🚀")