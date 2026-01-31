import requests
from lxml import etree

API_KEY = "31e53c0afb4f229a214ef69e5f94c84e0375289c"
url = "https://data.bus-data.dft.gov.uk/api/v1/datafeed/"

bus_route = input("Enter bus route number: ")

params = {
    "api_key": API_KEY,
    "boundingBox": "-0.952353,50.844956,-0.926429,50.852274",
    "lineRef": bus_route
}

response = requests.get(url, params=params)

if response.status_code == 200:
    root = etree.fromstring(response.content)
    ns = {'siri': 'http://www.siri.org.uk/siri'}
    
    vehicles = root.findall('.//siri:VehicleActivity', namespaces=ns)
    
    if len(vehicles) > 0:
        print(f"\nFound {len(vehicles)} bus(es). Showing detailed XML for first bus:\n")
        print("="*80)
        
        # Print the raw XML for the first vehicle to see what's actually there
        first_vehicle = vehicles[0]
        print(etree.tostring(first_vehicle, pretty_print=True, encoding='unicode'))
        
    else:
        print(f"No buses found for route {bus_route}")
else:
    print(f"Error: {response.status_code}")