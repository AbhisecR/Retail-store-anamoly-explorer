# app.py
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from src.email_alert import send_detailed_email
from src.anomaly import run_detection

st.set_page_config(page_title="Retail Anomaly Explorer", layout="wide")
st.title("Retail Sales — Anomaly Explorer")

st.markdown("""
Ideal CSV fields:
`Date, Store, Sales, Customers, Open, Promo, StateHoliday, SchoolHoliday`  
or test with the sample file in `data/sample_sales.csv`.
""")


if "anomalies" not in st.session_state:
    st.session_state.anomalies = pd.DataFrame()
if "fig1" not in st.session_state:
    st.session_state.fig1 = None
if "fig2" not in st.session_state:
    st.session_state.fig2 = None
if "selected_store" not in st.session_state:
    st.session_state.selected_store = None
if "last_run_params" not in st.session_state:
    st.session_state.last_run_params = {}

@st.cache_data
def load_data(file):
    return pd.read_csv(file, parse_dates=["Date"])


uploaded = st.file_uploader("Upload retail CSV", type=["csv"])
if uploaded is None:
    st.info("No file uploaded. Using sample data from data/sample_sales.csv")
    df = load_data("data/sample_sales.csv")
else:
    df = load_data(uploaded)


if "Open" in df.columns:
    df = df[df["Open"] == 1]


expected_min = {"Date", "Store", "Sales"}
missing = expected_min - set(df.columns)
if missing:
    st.error(f"Missing required columns: {missing}. Please provide at least Date, Store, Sales.")
    st.stop()


st.sidebar.header("Detection Settings")
method = st.sidebar.selectbox("Detection Method", ["zscore", "mad"])
window = st.sidebar.slider("Rolling Window (days)", 3, 30, 7)
threshold = st.sidebar.slider("Threshold (higher = fewer anomalies)", 1.0, 5.0, 3.0)

store_ids = sorted(df["Store"].unique())
max_stores = len(store_ids)
multi_store_min = st.sidebar.slider(
    "Minimum stores for multi-store flag", 1, max_stores, min(3, max_stores)
)

selected_store = st.sidebar.selectbox("Select Store", store_ids)
multi_store_mode = st.sidebar.checkbox("Run detection across ALL stores (slower)", value=False)


recipient_email = st.sidebar.text_input("Recipient Email for Report", value="owner@example.com")


run_clicked = st.button("Run Anomaly Detection")

if run_clicked:
    st.info("Detecting anomalies...")
    
    if multi_store_mode:
        total_stores = len(store_ids)
        progress = st.progress(0)
        status_text = st.empty()
        results = []

        for i, sid in enumerate(store_ids, start=1):
            status_text.text(f"Processing Store {sid} ({i}/{total_stores})")
            store_df = df[df["Store"] == sid]
           
            anomalies_one = run_detection(
                store_df, method=method, window=window, threshold=threshold, multi_store_min=1
            )
            results.append(anomalies_one)
            progress.progress(i / total_stores)

        progress.empty()
        status_text.empty()

        if results:
            all_anoms = pd.concat(results, ignore_index=True)
        else:
            all_anoms = pd.DataFrame()

       
        if not all_anoms.empty:
            multi_days = (
                all_anoms
                .groupby("Date")["Store"]
                .nunique()
                .reset_index(name="nstores")
            )
            trigger_days = set(multi_days.loc[multi_days["nstores"] >= multi_store_min, "Date"])
            all_anoms["Multi_store"] = all_anoms["Date"].isin(trigger_days)
        else:
            all_anoms["Multi_store"] = []

        anomalies = all_anoms[all_anoms["Store"] == selected_store].copy()

    else:
        store_df = df[df["Store"] == selected_store]
        anomalies = run_detection(
            store_df, method=method, window=window, threshold=threshold, multi_store_min=1
        ).copy()
      

    st.session_state.anomalies = anomalies
    st.session_state.selected_store = selected_store

    
    st.subheader(f"Anomalies for Store {selected_store}")
    st.write(f"Total anomalies detected: {len(anomalies)}")

    cols = ["Date", "Sales", "score", "Cause"]
    if "Customers" in anomalies.columns:
        cols.insert(2, "Customers")
    if "Multi_store" in anomalies.columns:
        cols.append("Multi_store")

    st.dataframe(anomalies[cols].head(50), use_container_width=True)

    
    store_plot_df = df[df["Store"] == selected_store].sort_values("Date").copy()
   
    fig1, ax1 = plt.subplots(figsize=(12, 4))
    ax1.plot(store_plot_df["Date"], store_plot_df["Sales"], label="Sales")
    if not anomalies.empty:
        ax1.scatter(anomalies["Date"], anomalies["Sales"], color="red", label="Anomalies")
    ax1.set_title(f"Sales with Anomalies — Store {selected_store}")
    ax1.legend()
    st.pyplot(fig1)

   
    store_plot_df["RollingMean"] = store_plot_df["Sales"].rolling(window=window, min_periods=1).mean()
    fig2, ax2 = plt.subplots(figsize=(12, 4))
    ax2.plot(store_plot_df["Date"], store_plot_df["Sales"], label="Sales")
    ax2.plot(store_plot_df["Date"], store_plot_df["RollingMean"], label=f"{window}-day Rolling Avg", color="orange")
    if not anomalies.empty:
        ax2.scatter(anomalies["Date"], anomalies["Sales"], color="red", label="Anomalies")
    ax2.set_title(f"Sales vs Rolling Average — Store {selected_store}")
    ax2.legend()
    st.pyplot(fig2)


    st.session_state.fig1 = fig1
    st.session_state.fig2 = fig2


    st.session_state.last_run_params = dict(
        method=method, window=window, threshold=threshold,
        selected_store=selected_store, multi_store_mode=multi_store_mode,
        multi_store_min=multi_store_min
    )


if st.sidebar.button("Send Detailed Email"):
    anomalies_ss = st.session_state.get("anomalies", pd.DataFrame())
    if anomalies_ss is None or anomalies_ss.empty:
        st.error("No anomalies available to email. Click **Run Anomaly Detection** first (or relax the threshold/window).")
    else:
        figs = []
        if st.session_state.get("fig1") is not None:
            figs.append(st.session_state.fig1)
        if st.session_state.get("fig2") is not None:
            figs.append(st.session_state.fig2)

        target_store = st.session_state.get("selected_store", selected_store)
        st.info("Sending email...")
        ok, msg = send_detailed_email(
            anomalies_ss, recipient_email, store_name=str(target_store), plots=figs
        )
        if ok:
            st.success(msg)
        else:
            st.error(msg)

