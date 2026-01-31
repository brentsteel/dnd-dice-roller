import requests

# Replace with your actual API key
API_KEY = "31e53c0afb4f229a214ef69e5f94c84e0375289c"

# SIRI-VM endpoint for real-time vehicle data
url = "https://data.bus-data.dft.gov.uk/api/v1/datafeed/"

headers = {
    "x-api-key": API_KEY
}

# Make the request
response = requests.get(url, headers=headers)

# Check if successful
if response.status_code == 200:
    print("Success! Here's the raw data:")
    print(response.text[:1000])  # Print first 1000 characters
else:
    print(f"Error: {response.status_code}")
    print(response.text)