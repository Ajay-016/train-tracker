from urllib import response

import requests
class IRCTC:

    def __init__(self):
        user_input = input("""How would you like to proceed?
        1. Enter 1 to check live train status
        2. Enter 2 to check PNR
        3. Enter 3 to check train schedule
        """)

        if user_input == "1":
            print("live train status")
        elif user_input == "2":
            print("PNR")
        elif user_input == "3":
            self.train_schedule()
        else:
            print("Invalid input please try again")


    def train_schedule(self):
        train_no = input("Enter the train number : ")
        self.fetch_data(train_no)

    def fetch_data(self,train_no):
        response = requests.get(
            f"https://api.railradar.in/v1/trains/{train_no}/live",
            headers={"Authorization": "Bearer rg_b53e39082d364c4e9307048fed24c68d"},
        )
        data = response.json()

        route = data["data"]["route"]

        print("\nTRAIN ROUTE DETAILS")
        print("-" * 90)

        for number, station in enumerate(route, start=1):
            station_name = station.get("stationName", "N/A")
            arrival = station.get("scheduledArrival", "N/A")
            departure = station.get("scheduledDeparture", "N/A")
            distance = station.get("distance", "N/A")

            print(f"{number}. {station_name}")
            print(f"   Arrival Time   : {arrival}")
            print(f"   Departure Time : {departure}")
            print(f"   Distance       : {distance} km")
            print("-" * 90)

obj = IRCTC()





