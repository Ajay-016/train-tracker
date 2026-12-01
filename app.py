
import streamlit as st
import requests
import pandas as pd
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Train Tracker",
    page_icon="🚆",
    layout="wide"
)

# App heading
st.title("🚆 Indian Train Tracker")
st.write("Enter your train number to view its complete route details.")

# Train number input
train_no = st.text_input(
    "Enter Train Number",
    placeholder="Example: 12273"
)


def format_time(value):
    if not value:
        return "N/A"

    try:
        return datetime.fromisoformat(value).strftime("%I:%M %p")
    except (ValueError, TypeError):
        return str(value)


# Search button
if st.button("Get Train Details"):

    if not train_no.isdigit():
        st.error("Please enter a valid train number.")

    else:
        try:
            url = f"https://api.railradar.in/v1/trains/{train_no}/live"

            headers = {
                "Authorization": f"Bearer {st.secrets['RAILRADAR_API_KEY']}"
            }

            with st.spinner("Fetching train details..."):

                response = requests.get(
                    url,
                    headers=headers,
                    timeout=20
                )

                response.raise_for_status()
                result = response.json()

            if result.get("success"):

                train_data = result["data"]
                route = train_data["route"]

                st.success("Train details fetched successfully!")

                st.subheader(
                    f"{train_data.get('trainName', 'Train')} "
                    f"({train_data.get('trainNumber', train_no)})"
                )

                col1, col2 = st.columns(2)

                with col1:
                    st.metric("Total Stations", len(route))

                with col2:
                    st.metric(
                        "Delay (minutes)",
                        train_data.get("delayMinutes", "N/A")
                    )

                # Extract station details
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

                st.subheader("Complete Train Route")

                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.error("Unable to fetch train details.")
                st.json(result)

        except requests.exceptions.RequestException as e:
            st.error(f"API request failed: {e}")

        except KeyError as e:
            st.error(f"Missing API data or configuration: {e}")

        except Exception as e:
            st.error(f"Something went wrong: {e}")




st.divider()

st.markdown(
    """
    <div style="text-align: center; padding: 15px;">
        <p>Thank you for using my website! 🚆</p>
        <p>
            If you have any suggestions, feel free to ping me at
            <a href="mailto:av7730748@gmail.com">
                av7730748@gmail.com
            </a>
        </p>
    </div>
    """,
    unsafe_allow_html=True
)