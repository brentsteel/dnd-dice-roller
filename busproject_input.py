import requests
from lxml import etree
from datetime import datetime

API_KEY = "31e53c0afb4f229a214ef69e5f94c84e0375289c"
url = "https://data.bus-data.dft.gov.uk/api/v1/datafeed/"

bus_route = input("Enter bus route number (e.g., 37, 700, 23): ")

params = {
    "api_key": API_KEY,
    "boundingBox": "-0.952353,50.844956,-0.926429,50.852274",
    "lineRef": bus_route
}

print(f"\nSearching for route {bus_route}...\n")

response = requests.get(url, params=params)

if response.status_code == 200:
    root = etree.fromstring(response.content)
    ns = {'siri': 'http://www.siri.org.uk/siri'}
    
    vehicles = root.findall('.//siri:VehicleActivity', namespaces=ns)
    
    if len(vehicles) == 0:
        print(f"No buses found for route {bus_route}")
    else:
        print(f"Found {len(vehicles)} bus(es) on route {bus_route}\n")
        print("="*80)
        
        for i, vehicle in enumerate(vehicles):
            mvj = vehicle.find('.//siri:MonitoredVehicleJourney', namespaces=ns)
            
            if mvj is not None:
                # Basic info
                line_ref = mvj.find('siri:PublishedLineName', namespaces=ns)
                direction = mvj.find('siri:DirectionRef', namespaces=ns)
                operator = mvj.find('siri:OperatorRef', namespaces=ns)
                vehicle_ref = mvj.find('siri:VehicleRef', namespaces=ns)
                
                # Journey info
                origin = mvj.find('siri:OriginName', namespaces=ns)
                destination = mvj.find('siri:DestinationName', namespaces=ns)
                departure_time = mvj.find('siri:OriginAimedDepartureTime', namespaces=ns)
                
                # Location
                location = mvj.find('siri:VehicleLocation', namespaces=ns)
                longitude = location.find('siri:Longitude', namespaces=ns) if location is not None else None
                latitude = location.find('siri:Latitude', namespaces=ns) if location is not None else None
                bearing = mvj.find('siri:Bearing', namespaces=ns)
                
                # Next stop info (if available)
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
                print(f"  Journey: {origin.text if origin is not None else '?'} → {destination.text if destination is not None else '?'}")
                
                if departure_time is not None:
                    print(f"  Departed Origin: {departure_time.text}")
                
                print(f"  Vehicle ID: {vehicle_ref.text if vehicle_ref is not None else 'Unknown'}")
                print(f"  Location: Lat {latitude.text if latitude is not None else '?'}, Lon {longitude.text if longitude is not None else '?'}")
                
                if bearing is not None:
                    print(f"  Heading: {bearing.text}° (0=N, 90=E, 180=S, 270=W)")
                
                if stop_name:
                    print(f"  ✓ Next Stop: {stop_name}")
                    if arrival_time:
                        print(f"  ✓ Expected Arrival: {arrival_time}")
                else:
                    print(f"  ⚠ Next stop info not available from this operator")
                
                print("-"*80)
        
else:
    print(f"Error: {response.status_code}")