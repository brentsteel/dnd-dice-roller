from flask import Flask, render_template, request
import requests
from lxml import etree

app = Flask(__name__)

# Your API configuration
API_KEY = "31e53c0afb4f229a214ef69e5f94c84e0375289c"
API_URL = "https://data.bus-data.dft.gov.uk/api/v1/datafeed/"
DEFAULT_BBOX = "-1.090925,50.799943,-0.780315,50.847740"  # Default area

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/list-all')
def list_all():
    params = {
        "api_key": API_KEY,
        "boundingBox": DEFAULT_BBOX
    }
    
    response = requests.get(API_URL, params=params)
    buses = []
    
    if response.status_code == 200:
        root = etree.fromstring(response.content)
        ns = {'siri': 'http://www.siri.org.uk/siri'}
        vehicles = root.findall('.//siri:VehicleActivity', namespaces=ns)
        
        for vehicle in vehicles:
            mvj = vehicle.find('.//siri:MonitoredVehicleJourney', namespaces=ns)
            
            if mvj is not None:
                line_ref = mvj.find('siri:PublishedLineName', namespaces=ns)
                if line_ref is None:
                    line_ref = mvj.find('siri:LineRef', namespaces=ns)
                
                operator = mvj.find('siri:OperatorRef', namespaces=ns)
                origin = mvj.find('siri:OriginName', namespaces=ns)
                destination = mvj.find('siri:DestinationName', namespaces=ns)
                
                location = mvj.find('siri:VehicleLocation', namespaces=ns)
                longitude = location.find('siri:Longitude', namespaces=ns) if location is not None else None
                latitude = location.find('siri:Latitude', namespaces=ns) if location is not None else None
                
                monitored_call = mvj.find('siri:MonitoredCall', namespaces=ns)
                stop_name = None
                if monitored_call is not None:
                    stop_name_elem = monitored_call.find('siri:StopName', namespaces=ns)
                    stop_name = stop_name_elem.text if stop_name_elem is not None else None
                
                buses.append({
                    'route': line_ref.text if line_ref is not None else 'Unknown',
                    'operator': operator.text if operator is not None else 'Unknown',
                    'origin': origin.text if origin is not None else '?',
                    'destination': destination.text if destination is not None else '?',
                    'latitude': latitude.text if latitude is not None else None,
                    'longitude': longitude.text if longitude is not None else None,
                    'next_stop': stop_name
                })
    
    return render_template('buses.html', buses=buses, title="All Buses in Area")

@app.route('/search', methods=['GET', 'POST'])
def search():
    buses = []
    route_number = None
    searched = False
    
    if request.method == 'POST':
        route_number = request.form.get('route_number')
        searched = True
        
        if route_number:
            params = {
                "api_key": API_KEY,
                "boundingBox": DEFAULT_BBOX,
                "lineRef": route_number
            }
            
            response = requests.get(API_URL, params=params)
            
            if response.status_code == 200:
                root = etree.fromstring(response.content)
                ns = {'siri': 'http://www.siri.org.uk/siri'}
                vehicles = root.findall('.//siri:VehicleActivity', namespaces=ns)
                
                for vehicle in vehicles:
                    mvj = vehicle.find('.//siri:MonitoredVehicleJourney', namespaces=ns)
                    
                    if mvj is not None:
                        line_ref = mvj.find('siri:PublishedLineName', namespaces=ns)
                        if line_ref is None:
                            line_ref = mvj.find('siri:LineRef', namespaces=ns)
                        
                        operator = mvj.find('siri:OperatorRef', namespaces=ns)
                        origin = mvj.find('siri:OriginName', namespaces=ns)
                        destination = mvj.find('siri:DestinationName', namespaces=ns)
                        
                        location = mvj.find('siri:VehicleLocation', namespaces=ns)
                        longitude = location.find('siri:Longitude', namespaces=ns) if location is not None else None
                        latitude = location.find('siri:Latitude', namespaces=ns) if location is not None else None
                        
                        monitored_call = mvj.find('siri:MonitoredCall', namespaces=ns)
                        stop_name = None
                        if monitored_call is not None:
                            stop_name_elem = monitored_call.find('siri:StopName', namespaces=ns)
                            stop_name = stop_name_elem.text if stop_name_elem is not None else None
                        
                        buses.append({
                            'route': line_ref.text if line_ref is not None else 'Unknown',
                            'operator': operator.text if operator is not None else 'Unknown',
                            'origin': origin.text if origin is not None else '?',
                            'destination': destination.text if destination is not None else '?',
                            'latitude': latitude.text if latitude is not None else None,
                            'longitude': longitude.text if longitude is not None else None,
                            'next_stop': stop_name
                        })
    
    return render_template('search.html', buses=buses, route_number=route_number, searched=searched)

@app.route('/map')
def map_view():
    # Get optional route filter from query parameter
    route_filter = request.args.get('route')
    
    # Get all buses with location data
    params = {
        "api_key": API_KEY,
        "boundingBox": DEFAULT_BBOX
    }
    
    # Add route filter if specified
    if route_filter:
        params["lineRef"] = route_filter
    
    response = requests.get(API_URL, params=params)
    buses = []
    all_routes = set()  # To collect all available routes
    
    if response.status_code == 200:
        root = etree.fromstring(response.content)
        ns = {'siri': 'http://www.siri.org.uk/siri'}
        vehicles = root.findall('.//siri:VehicleActivity', namespaces=ns)
        
        for vehicle in vehicles:
            mvj = vehicle.find('.//siri:MonitoredVehicleJourney', namespaces=ns)
            
            if mvj is not None:
                line_ref = mvj.find('siri:PublishedLineName', namespaces=ns)
                if line_ref is None:
                    line_ref = mvj.find('siri:LineRef', namespaces=ns)
                
                route = line_ref.text if line_ref is not None else 'Unknown'
                all_routes.add(route)
                
                operator = mvj.find('siri:OperatorRef', namespaces=ns)
                destination = mvj.find('siri:DestinationName', namespaces=ns)
                
                location = mvj.find('siri:VehicleLocation', namespaces=ns)
                longitude = location.find('siri:Longitude', namespaces=ns) if location is not None else None
                latitude = location.find('siri:Latitude', namespaces=ns) if location is not None else None
                
                # Only add buses with valid location data
                if latitude is not None and longitude is not None:
                    buses.append({
                        'route': route,
                        'operator': operator.text if operator is not None else 'Unknown',
                        'destination': destination.text if destination is not None else '?',
                        'latitude': float(latitude.text),
                        'longitude': float(longitude.text)
                    })
    
    # Sort routes for dropdown
    sorted_routes = sorted(all_routes, key=lambda x: (x.isdigit() and int(x) or float('inf'), x))
    
    return render_template('map.html', buses=buses, routes=sorted_routes, selected_route=route_filter)

if __name__ == '__main__':
    app.run(debug=True)