import altair as alt
import joblib
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="EV Companion", page_icon="🔋", layout="wide")

saved = joblib.load("ev_model.joblib")
model = saved["model"]
columns = saved["columns"]
mae = saved["mae"]

st.title("🔋 EV Companion")
st.write("Estimate your electric car's energy use for a trip.")

left, right = st.columns([1.4, 1], gap="large")

# ---------- right side: inputs and the Predict button
with right:
    st.subheader("Trip")
    vehicle = st.selectbox("Vehicle", ["BEV1", "BEV2"])
    temp = st.slider("Outside temperature (°C)", -1, 33, 15)
    speed = st.slider("Average speed (km/h)", 10, 110, 50)
    stopped = st.slider("Time nearly stopped (%)", 0, 60, 15)
    km = st.number_input("Trip distance (km)", 5, 280, 20)
    battery = st.number_input("Battery size (kWh)", 20, 120, 60)

    row = pd.DataFrame([{
        "mean_speed": speed,
        "pct_stopped": stopped,
        "ambient_C": temp,
        "km": km,
        "vehicle_BEV1": 1 if vehicle == "BEV1" else 0,
        "vehicle_BEV2": 1 if vehicle == "BEV2" else 0,
    }])[columns]

    clicked = st.button("Predict", type="primary")
    if clicked:
        wh_per_km = float(model.predict(row)[0])
        trip_kwh = wh_per_km * km / 1000
        st.metric("Estimated consumption", f"{wh_per_km:.0f} Wh/km")
        st.write(f"Typical error: about ±{mae:.0f} Wh/km")
        st.write(f"Trip energy: {trip_kwh:.1f} kWh, "
                 f"about {trip_kwh / battery * 100:.0f}% of your battery")

# ---------- left side: graph that follows the sliders
options = {
    "Outside temperature (°C)": ("ambient_C", -1, 33, temp),
    "Average speed (km/h)": ("mean_speed", 10, 110, speed),
    "Time nearly stopped (%)": ("pct_stopped", 0, 60, stopped),
}

with left:
    choice = st.selectbox("Show how consumption changes with", list(options.keys()))
    column_name, low, high, current = options[choice]

    xs = np.arange(low, high + 1)
    sweep = pd.concat([row] * len(xs), ignore_index=True)
    sweep[column_name] = xs
    curve = pd.DataFrame({"x": xs, "wh": model.predict(sweep[columns])})
    here = pd.DataFrame({"x": [current], "wh": [float(model.predict(row)[0])]})

    dark = st.context.theme.type == "dark"
    color = "#2DD4BF" if dark else "#0F766E"

    line = alt.Chart(curve).mark_line(color=color, strokeWidth=3).encode(
        x=alt.X("x:Q", title=choice, scale=alt.Scale(domain=[low, high], nice=False)),
        y=alt.Y("wh:Q", title="Wh/km", scale=alt.Scale(zero=False)))
    dot = alt.Chart(here).mark_point(color=color, filled=True, size=160).encode(x="x:Q", y="wh:Q")

    st.altair_chart((line + dot).properties(height=380), width="stretch")
    st.caption("The line shows the model's estimate while only the chosen input changes. "
               "The dot is your current setting.")

st.caption("Data: KU Leuven BEV energy dynamics dataset (CC BY 4.0), DOI 10.48804/8KPDTW.")
