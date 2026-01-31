import requests
from lxml import etree
from datetime import datetime

API_KEY = "31e53c0afb4f229a214ef69e5f94c84e0375289c"
url = "https://data.bus-data.dft.gov.uk/api/v1/datafeed/"

params = {
    "api_key": API_KEY,
    "boundingBox": "-0.992285,50.836070,-0.886871,50.862252" #Emsworth area
}

response = requests.get(url, params=params)

if response.status_code == 200:
    root = etree.fromstring(response.content)
    ns = {'siri': 'http://www.siri.org.uk/siri'}
    
    vehicles = root.findall('.//siri:VehicleActivity', namespaces=ns)
    
    print(f"Found {len(vehicles)} buses\n")
    print("="*80)
    
    for i, vehicle in enumerate(vehicles[:10]):
        mvj = vehicle.find('.//siri:MonitoredVehicleJourney', namespaces=ns)
        
        if mvj is not None:
            # Basic info
            line_ref = mvj.find('siri:LineRef', namespaces=ns)
            direction = mvj.find('siri:DirectionRef', namespaces=ns)
            operator = mvj.find('siri:OperatorRef', namespaces=ns)
            vehicle_ref = mvj.find('siri:VehicleRef', namespaces=ns)
            
            # Location
            location = mvj.find('siri:VehicleLocation', namespaces=ns)
            longitude = location.find('siri:Longitude', namespaces=ns) if location is not None else None
            latitude = location.find('siri:Latitude', namespaces=ns) if location is not None else None
            
            # Next stop info
            monitored_call = mvj.find('siri:MonitoredCall', namespaces=ns)
            stop_name = None
            arrival_time = None
            
            if monitored_call is not None:
                stop_name_elem = monitored_call.find('siri:StopName', namespaces=ns)
                stop_name = stop_name_elem.text if stop_name_elem is not None else None
                
                arrival_elem = monitored_call.find('siri:ExpectedArrivalTime', namespaces=ns)
                if arrival_elem is not None:
                    arrival_time = arrival_elem.text
            
            # Display
            print(f"\nBus {i+1}:")
            print(f"  Route: {line_ref.text if line_ref is not None else 'Unknown'}")
            print(f"  Operator: {operator.text if operator is not None else 'Unknown'}")
            print(f"  Direction: {direction.text if direction is not None else 'Unknown'}")
            print(f"  Vehicle ID: {vehicle_ref.text if vehicle_ref is not None else 'Unknown'}")
            print(f"  Location: {latitude.text if latitude is not None else '?'}, {longitude.text if longitude is not None else '?'}")
            
            if stop_name:
                print(f"  Next Stop: {stop_name}")
            if arrival_time:
                print(f"  Expected Arrival: {arrival_time}")
            
            print("-"*80)
        
else:
    print(f"Error: {response.status_code}")