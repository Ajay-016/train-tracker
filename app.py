
import streamlit as st
import requests
import pandas as pd
from datetime import datetime

# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Indian Train Tracker",
    page_icon="🚆",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
    .stApp {
        background: #f3f6fc;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 1rem;
        max-width: 1250px;
    }

    .hero {
        background: linear-gradient(120deg, #071b42, #164b8e);
        padding: 35px;
        border-radius: 18px;
        color: white;
        margin-bottom: 25px;
    }

    .hero h1 {
        color: white;
        font-size: 38px;
        margin-bottom: 5px;
    }

    .hero p {
        color: #d8e6ff;
        font-size: 16px;
        margin-bottom: 0;
    }

    .train-card {
        background: white;
        padding: 22px;
        border-radius: 15px;
        border: 1px solid #e1e8f0;
        margin-top: 15px;
        margin-bottom: 15px;
    }

    .train-card h3 {
        color: #10264d;
        margin-bottom: 5px;
    }

    .train-card p {
        color: #64748b;
        margin-bottom: 0;
    }

    .section-title {
        color: #10264d;
        font-size: 23px;
        font-weight: 700;
        margin-top: 25px;
        margin-bottom: 12px;
    }

    div.stButton > button {
        background: #1765e8;
        color: white;
        border: none;
        border-radius: 9px;
        height: 45px;
        font-weight: 600;
        width: 100%;
    }

    div.stButton > button:hover {
        background: #0e4fbd;
        color: white;
    }

    footer {
        visibility: hidden;
    }

    .custom-footer {
        background: #071b42;
        color: white;
        text-align: center;
        padding: 22px;
        border-radius: 12px;
        margin-top: 40px;
    }

    .custom-footer a {
        color: #ffd54f;
        text-decoration: none;
    }
</style>
""", unsafe_allow_html=True)


# ---------------- HEADER ----------------

st.markdown("""
<div class="hero">
    <h1>🚆 Indian Train Tracker</h1>
    <p>Real-time train information, route details and more.</p>
</div>
""", unsafe_allow_html=True)


# ---------------- TIME FORMATTER ----------------

def format_time(value):
    if not value:
        return "N/A"

    try:
        return datetime.fromisoformat(value).strftime("%I:%M %p")
    except (ValueError, TypeError):
        return str(value)


# ---------------- API FUNCTION ----------------

@st.cache_data(ttl=60)
def fetch_train_data(train_no):

    url = f"https://api.railradar.in/v1/trains/{train_no}/live"

    headers = {
        "Authorization": f"Bearer {st.secrets['RAILRADAR_API_KEY']}"
    }

    response = requests.get(
        url,
        headers=headers,
        timeout=20
    )

    response.raise_for_status()

    return response.json()


# ---------------- SEARCH SECTION ----------------

st.markdown('<div class="section-title">🔍 Find Your Train</div>',
            unsafe_allow_html=True)

col1, col2 = st.columns([4, 1])

with col1:
    train_no = st.text_input(
        "Train Number",
        placeholder="Enter train number, e.g. 12273",
        label_visibility="collapsed"
    )

with col2:
    search = st.button("Get Train Details")


# ---------------- FETCH AND DISPLAY ----------------

if search:

    train_no = train_no.strip()

    if not train_no.isdigit():
        st.error("Please enter a valid train number.")

    else:
        try:
            with st.spinner("Fetching train information..."):

                result = fetch_train_data(train_no)

            if result.get("success"):

                train_data = result["data"]
                route = train_data.get("route", [])

                st.success("Train details fetched successfully!")

                # Train overview
                st.markdown(
                    f"""
                    <div class="train-card">
                        <h3>🚆 {train_data.get('trainName', 'Train')}</h3>
                        <p>Train Number: {train_data.get('trainNumber', train_no)}</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                # Metrics
                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric("Total Stations", len(route))

                with col2:
                    st.metric(
                        "Delay",
                        f"{train_data.get('delayMinutes', 'N/A')} min"
                        if train_data.get("delayMinutes") is not None
                        else "N/A"
                    )

                with col3:
                    distance = (
                        route[-1].get("distance", "N/A")
                        if route else "N/A"
                    )
                    st.metric("Total Distance", f"{distance} km")

                # Route details
                st.markdown(
                    '<div class="section-title">📍 Complete Train Route</div>',
                    unsafe_allow_html=True
                )

                station_details = []

                for number, station in enumerate(route, start=1):

                    station_details.append({
                        "No.": number,
                        "Station Code": station.get("stationCode", "N/A"),
                        "Station Name": station.get("stationName", "N/A"),
                        "Arrival": format_time(
                            station.get("scheduledArrival")
                        ),
                        "Departure": format_time(
                            station.get("scheduledDeparture")
                        ),
                        "Distance (km)": station.get("distance", "N/A")
                    })

                df = pd.DataFrame(station_details)

                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True,
                    height=500
                )

            else:
                st.error("Unable to fetch train details.")
                st.json(result)

        except requests.exceptions.RequestException as e:
            st.error(f"API request failed: {e}")

        except Exception as e:
            st.error(f"Something went wrong: {e}")


st.markdown("---")

st.subheader("🎫 Want to book this train?")

st.write(
    "Continue to the official IRCTC website "
    "to check availability and book your ticket."
)

st.link_button(
    "Book Ticket on IRCTC ↗",
    "https://www.irctc.co.in/eticket/",
    use_container_width=True
)


# ---------------- FOOTER ----------------

st.markdown("""
<div class="custom-footer">
    <p>❤️ Thank you for using my website!</p>
    <p>
        If you have any suggestions, feel free to ping me at
        <a href="mailto:av7730748@gmail.com">
            av7730748@gmail.com
        </a>
    </p>
    <p>🚆 Happy Journey!</p>
</div>
""", unsafe_allow_html=True)
