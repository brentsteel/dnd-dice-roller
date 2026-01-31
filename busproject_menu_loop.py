import requests
from lxml import etree

API_KEY = "31e53c0afb4f229a214ef69e5f94c84e0375289c"
url = "https://data.bus-data.dft.gov.uk/api/v1/datafeed/"

# Predefined areas (you can add more)
AREAS = {
    "1": {"name": "Emsworth and Chichester", "bbox": "-1.090925,50.799943,-0.780315,50.847740"},
    "2": {"name": "London Central", "bbox": "-0.2,51.4,0.1,51.6"},
    "3": {"name": "Custom", "bbox": None}  # User enters their own
}

def get_area_choice():
    """Display area options and get user choice"""
    print("\nSelect an area:")
    print("1. Emsworth and Chichester")
    print("2. London Central")
    print("3. Custom coordinates")
    
    choice = input("\nEnter area (1-4): ").strip()
    
    if choice in AREAS:
        if choice == "3":
            # Custom coordinates
            print("\nEnter bounding box coordinates:")
            print("Format: minLon,minLat,maxLon,maxLat")
            print("Example: -0.2,51.4,0.1,51.6")
            bbox = input("Coordinates: ").strip()
            return "Custom Area", bbox
        else:
            return AREAS[choice]["name"], AREAS[choice]["bbox"]
    else:
        print("Invalid choice, using default area")
        return AREAS["1"]["name"], AREAS["1"]["bbox"]

def display_buses(vehicles, ns, search_type, search_value=None):
    """Display bus information"""
    if len(vehicles) == 0:
        if search_type == "route":
            print(f"No buses found for route {search_value}")
        else:
            print("No buses found in this area")
        return
    
    if search_type == "route":
        print(f"Found {len(vehicles)} bus(es) on route {search_value}\n")
    else:
        print(f"Found {len(vehicles)} bus(es) in the area\n")
    
    print("="*80)
    
    for i, vehicle in enumerate(vehicles):
        try:
            mvj = vehicle.find('.//siri:MonitoredVehicleJourney', namespaces=ns)
            
            if mvj is not None:
                # Basic info
                line_ref = mvj.find('siri:PublishedLineName', namespaces=ns)
                if line_ref is None:
                    line_ref = mvj.find('siri:LineRef', namespaces=ns)
                
                operator = mvj.find('siri:OperatorRef', namespaces=ns)
                vehicle_ref = mvj.find('siri:VehicleRef', namespaces=ns)
                
                # Journey info
                origin = mvj.find('siri:OriginName', namespaces=ns)
                destination = mvj.find('siri:DestinationName', namespaces=ns)
                
                # Location
                location = mvj.find('siri:VehicleLocation', namespaces=ns)
                longitude = location.find('siri:Longitude', namespaces=ns) if location is not None else None
                latitude = location.find('siri:Latitude', namespaces=ns) if location is not None else None
                bearing = mvj.find('siri:Bearing', namespaces=ns)
                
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
                print(f"  Journey: {origin.text if origin is not None else '?'} → {destination.text if destination is not None else '?'}")
                print(f"  Vehicle ID: {vehicle_ref.text if vehicle_ref is not None else 'Unknown'}")
                print(f"  Location: Lat {latitude.text if latitude is not None else '?'}, Lon {longitude.text if longitude is not None else '?'}")
                
                if bearing is not None:
                    print(f"  Heading: {bearing.text}°")
                
                if stop_name:
                    print(f"  ✓ Next Stop: {stop_name}")
                    if arrival_time:
                        print(f"  ✓ Expected Arrival: {arrival_time}")
                else:
                    print(f"  ⚠ Next stop info not available")
                
                print("-"*80)
                
        except Exception as e:
            print(f"\nBus {i+1}: Error processing - {str(e)}")
            print("-"*80)

# Main program loop
while True:
    print("\n" + "="*80)
    print("BUS TRACKER - BODS API")
    print("="*80)
    
    # Get area
    area_name, bbox = get_area_choice()
    print(f"\nUsing area: {area_name}")
    
    # Display search menu
    print("\nWhat would you like to do?")
    print("1. List all buses in the area")
    print("2. Search for a specific route")
    print("3. Exit")
    
    choice = input("\nEnter your choice (1-3): ").strip()
    
    if choice == "3":
        print("\nThank you for using Bus Tracker. Goodbye!")
        break
    
    # Set up parameters
    params = {
        "api_key": API_KEY,
        "boundingBox": bbox
    }
    
    search_type = "all"
    search_value = None
    
    if choice == "2":
        bus_route = input("\nEnter bus route number: ")
        params["lineRef"] = bus_route
        search_type = "route"
        search_value = bus_route
        print(f"\nSearching for route {bus_route}...\n")
    elif choice == "1":
        print("\nListing all buses in the area...\n")
    else:
        print("Invalid choice. Please try again.")
        continue
    
    # Make API request
    response = requests.get(url, params=params)
    
    if response.status_code == 200:
        root = etree.fromstring(response.content)
        ns = {'siri': 'http://www.siri.org.uk/siri'}
        vehicles = root.findall('.//siri:VehicleActivity', namespaces=ns)
        
        display_buses(vehicles, ns, search_type, search_value)
        
    else:
        print(f"Error: {response.status_code}")
        print(response.text)
    
    # Ask if user wants to continue
    print("\n" + "="*80)
    continue_choice = input("\nWould you like to make another search? (y/n): ").strip().lower()
    if continue_choice != 'y':
        print("\nThank you for using Bus Tracker. Goodbye!")
        break