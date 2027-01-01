# ------------------------------------------------------------
# WeatherFlow: extract weather data from the Open-Meteo API
# ------------------------------------------------------------

# "import" loads a library so that this file can use it.
# "requests" is a library for sending HTTP requests. We use it
# to call the API because it is simpler than Python's built-in urllib.
import requests

# "json" is a built-in library that reads and writes JSON.
# We use it to save the API reply to a file.
import json

# "datetime" gives the current date and time.
# We use it so that each run gets its own file name.
from datetime import datetime

# "Path" (from the built-in "pathlib") handles folders and file paths.
# "from ... import ..." loads just one item from a library.
from pathlib import Path


# The address (endpoint) we send the request to.
# Capital letters are a naming convention for constants,
# meaning values we don't intend to change while the script runs.
URL = "https://api.open-meteo.com/v1/forecast"

# A dictionary ({key: value} pairs) describing what we want.
# requests adds these to the URL as query parameters.
params = {
    "latitude": 17.385,       # location: north-south position (Hyderabad)
    "longitude": 78.4867,     # location: east-west position (Hyderabad)
    # the hourly measurements we want, separated by commas
    "hourly": "temperature_2m,relative_humidity_2m,precipitation",
    "timezone": "Asia/Kolkata",  # return timestamps in Indian time
    "forecast_days": 1,          # today only
}

# requests.get() sends a GET request, which asks a server for data.
# params=params attaches our dictionary to the URL.
# timeout=30 gives up if the server stops responding for 30 seconds.
# The server's reply is stored in "response".
response = requests.get(URL, params=params, timeout=30)

# Raise an error and stop if the status code shows a failure (4xx or 5xx).
# This prevents us from treating an error reply as weather data.
response.raise_for_status()

# The reply arrives as JSON text. .json() converts it
# into a Python dictionary that we can work with.
data = response.json()

# print() shows output in the terminal.
# data["hourly"]["time"] looks up "hourly", then "time" inside it.
# [:3] is a slice that takes only the first three items.
print(data["hourly"]["time"][:3])
print(data["hourly"]["temperature_2m"][:3])

# The folder for raw files. "/" joins the parts of a path.
# __file__ is this script; .parent.parent goes up from src to the project folder.
raw_dir = Path(__file__).parent.parent / "data" / "raw"

# Create the folder. parents=True also creates "data" if it is missing.
# exist_ok=True means no error if the folder already exists.
raw_dir.mkdir(parents=True, exist_ok=True)

# The current time as text, such as 20270101_173000.
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

# The "f" before the quotes lets us put a variable inside {}.
file_path = raw_dir / f"weather_{timestamp}.json"

# "with" closes the file automatically, even if an error occurs.
# "w" means write mode; utf-8 is the text encoding.
# "as file" gives the opened file a name we can use.
with open(file_path, "w", encoding="utf-8") as file:
    # dump() writes the dictionary to the file as JSON.
    # indent=2 makes it easy to read.
    json.dump(data, file, indent=2)

print(f"Saved raw data to {file_path}")