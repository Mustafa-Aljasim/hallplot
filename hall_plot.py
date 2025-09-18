import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# --- Streamlit App ---
st.title("Hall Plot Generator for Injection Wells")

st.write("""
This app generates a **Hall Plot** from injection well data.  
Upload your CSV/Excel file containing injection rate and injection pressure.  
""")

# --- File Upload ---
uploaded_file = st.file_uploader("Upload your injection data (CSV or Excel)", type=["csv", "xlsx"])

if uploaded_file:
    # Read file
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    st.write("### Preview of Uploaded Data")
    st.dataframe(df.head())

    # --- User Inputs ---
    st.sidebar.header("Inputs")

    # Select columns
    rate_col = st.sidebar.selectbox("Select Injection Rate Column (Q, e.g. bbl/day)", df.columns)
    pwf_col = st.sidebar.selectbox("Select Injection Pressure Column (Pwf, psi)", df.columns)

    # Reservoir pressure
    Pres = st.sidebar.number_input("Reservoir Pressure (psi)", value=2500.0)

    # Time interval
    dt = st.sidebar.number_input("Time Interval per Record (days)", value=30.0)

    if st.sidebar.button("Generate Hall Plot"):
        # --- Calculations ---
        Q = df[rate_col].astype(float)
        Pwf = df[pwf_col].astype(float)

        deltaP = Pwf - Pres
        resistance = deltaP / Q

        cum_injection = (Q * dt).cumsum()
        cum_resistance = resistance.cumsum()

        results = pd.DataFrame({
            "Injection_Rate(Q)": Q,
            "Pwf": Pwf,
            "DeltaP": deltaP,
            "DeltaP_div_Q": resistance,
            "Injected_Volume": Q * dt,
            "Cum_Injection": cum_injection,
            "Cum_DeltaP_div_Q": cum_resistance
        })

        st.write("### Computed Results")
        st.dataframe(results)

        # --- Plot ---
        fig, ax = plt.subplots(figsize=(8,6))
        ax.plot(cum_injection, cum_resistance, marker='o', linewidth=2)
        ax.set_title("Hall Plot", fontsize=14)
        ax.set_xlabel("Cumulative Injection (bbl or m³)")
        ax.set_ylabel("Cumulative ΔP / Q")
        ax.grid(True, linestyle="--", alpha=0.7)

        st.pyplot(fig)

        # --- Download results ---
        csv = results.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Results as CSV",
            data=csv,
            file_name="hall_plot_results.csv",
            mime="text/csv"
        )

else:
    st.info("👆 Upload a file to get started.")
