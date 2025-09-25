# app.py
import streamlit as st
import math

# --- Unit definitions (unit -> factor to base unit) ---
UNIT_FACTORS = {
    "Mass": {
        "g": 1.0,
        "kg": 1000.0,
        "mg": 0.001,
        "lb": 453.59237,
        "oz": 28.349523125,
    },
    "Length": {
        "m": 1.0,
        "cm": 0.01,
        "mm": 0.001,
        "km": 1000.0,
        "in": 0.0254,
        "ft": 0.3048,
        "yd": 0.9144,
        "mile": 1609.344,
    },
    "Volume": {
        "L": 1.0,
        "mL": 0.001,
        "cup": 0.2365882365,
        "pt": 0.473176473,
        "gal": 3.785411784,
    },
}
TEMP_UNITS = ["C", "F", "K"]

BASE_UNIT = {"Mass": "g", "Length": "m", "Volume": "L"}

# --- Helpers ---
def pretty(n):
    """Return a readable string for a float: integer without .0, otherwise trimmed decimals."""
    try:
        f = float(n)
    except Exception:
        return str(n)
    if math.isfinite(f):
        if float(f).is_integer():
            return str(int(round(f)))
        s = f"{f:.10f}".rstrip("0").rstrip(".")
        return s
    return str(f)

def convert_temperature(value, fr, to):
    """Convert temperature via Celsius as intermediate."""
    v = float(value)
    # to Celsius
    if fr == "C":
        c = v
    elif fr == "F":
        c = (v - 32.0) * 5.0 / 9.0
    elif fr == "K":
        c = v - 273.15
    else:
        raise ValueError("Unknown temp unit")

    # from Celsius to target
    if to == "C":
        out = c
    elif to == "F":
        out = c * 9.0 / 5.0 + 32.0
    elif to == "K":
        out = c + 273.15
    else:
        raise ValueError("Unknown temp unit")

    steps = (
        f"Step:\n"
        f"  {pretty(v)} {fr} → Celsius = {pretty(c)} °C\n"
        f"  Celsius → {to} = {pretty(out)} {to}"
    )
    return out, steps

def convert_generic(value, category, fr, to):
    """Convert categories that use multiplicative factors (Mass, Length, Volume)."""
    factors = UNIT_FACTORS.get(category)
    if fr not in factors or to not in factors:
        raise ValueError("Unknown unit for this category")
    v = float(value)
    factor_fr = factors[fr]   # unit -> base
    factor_to = factors[to]
    value_in_base = v * factor_fr
    result = value_in_base / factor_to
    base = BASE_UNIT.get(category, "base")
    steps = (
        f"Step:\n"
        f"  {pretty(v)} {fr} × {pretty(factor_fr)} = {pretty(value_in_base)} {base} (base)\n"
        f"  {pretty(value_in_base)} {base} ÷ {pretty(factor_to)} = {pretty(result)} {to}"
    )
    return result, steps

# --- Streamlit UI ---
st.set_page_config(page_title="Unit Converter", layout="centered")
st.title("🔁 Simple Unit Converter")
st.write("Convert Mass, Length, Volume, and Temperature units. No API keys required.")

category = st.selectbox("Category", ["Mass", "Length", "Volume", "Temperature"])

# prepare units list for selectboxes
if category == "Temperature":
    units = TEMP_UNITS
else:
    units = list(UNIT_FACTORS[category].keys())

col1, col2 = st.columns(2)
with col1:
    from_unit = st.selectbox("From unit", units, index=0)
with col2:
    to_unit = st.selectbox("To unit", units, index=1 if len(units) > 1 else 0)

# numeric input as text to allow large/small scientific notation if needed
value_input = st.text_input("Value to convert", value="1")

if st.button("Convert"):
    # Validate numeric input
    try:
        v_float = float(value_input)
    except Exception:
        st.error("❗ Please enter a valid number (e.g., 1, 2.5, 1e3).")
    else:
        # For non-temperature, require non-negative values (common sense)
        if category != "Temperature" and v_float < 0:
            st.error("❗ Please enter a non-negative value for mass/length/volume.")
        else:
            try:
                if category == "Temperature":
                    out, steps = convert_temperature(v_float, from_unit, to_unit)
                else:
                    out, steps = convert_generic(v_float, category, from_unit, to_unit)
                # Display result and steps
                st.markdown("### ✅ Result")
                st.write(f"**{pretty(out)} {to_unit}**")
                st.markdown("---")
                st.markdown("**Conversion steps**")
                st.text(steps)
            except Exception as e:
                st.error(f"Conversion error: {e}")

st.markdown("---")
st.caption("Tip: To add more units, edit the UNIT_FACTORS dictionary in this file. This tool is educational, not for professional measurement certification.")
