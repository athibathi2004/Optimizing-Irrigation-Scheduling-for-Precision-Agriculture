import requests
import pandas as pd
import time
import random


API_KEY = '1fe1ac47121e0b87282c244c8f59c08b'
LAT = '16.5167'
LON = '80.6167'

def get_weather_data(api_key, lat, lon):
    url = f"http://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&appid={api_key}&units=metric"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()
    else:
        print("Error fetching weather data")
        return None


def parse_weather_data(weather_data):
    for forecast in weather_data['list']:
        dt = forecast['dt_txt']
        temp = forecast['main']['temp']
        humidity = forecast['main']['humidity']
        rain = forecast.get('rain', {}).get('3h', 0)
        pop = forecast.get('pop', 0)
        wind_speed = forecast['wind']['speed']
        print(dt,temp,humidity,rain,pop,wind_speed)
        
        
        yield {
            'datetime': dt,
            'temperature': temp,
            'humidity': humidity,
            'rain_3h': rain,
            'precipitation_probability': pop,
            'wind_speed': wind_speed
        }

def collect_moisture_data(fields):
 
    moisture_data = {f"Field_{i+1}": random.uniform(0, 1) for i in range(fields)}
    return moisture_data

def efficient_water_allocation(moisture_data, weather_data, crop_water_requirement):
    irrigation_plan = {}
    
    
    current_weather = next(weather_data)
    rain = current_weather['rain_3h']
    temp = current_weather['temperature']
    humidity = current_weather['humidity']
    
    
    rain_factor = 1 - min(rain / 10, 1) 
    temp_factor = 1 + (temp - 25) / 25  
    humidity_factor = 1 - (humidity / 100) 
    
    
    for field, moisture in moisture_data.items():
        
        irrigation_need = crop_water_requirement[field] * (1 - moisture)
        
        irrigation_need *= rain_factor
        irrigation_need *= temp_factor
        irrigation_need *= humidity_factor
        
        irrigation_plan[field] = irrigation_need
    
  
    total_water = 100  
    total_need = sum(irrigation_plan.values())
    
    if total_need > total_water:
        scaling_factor = total_water / total_need
        irrigation_plan = {field: need * scaling_factor for field, need in irrigation_plan.items()}
    
    return irrigation_plan


fields = 5
crop_water_requirement = {
    'Field_1': 1.0, 
    'Field_2': 1.2,
    'Field_3': 0.9,
    'Field_4': 1.1,
    'Field_5': 0.8
}

def irrigation_system(api_key, lat, lon, fields):
    while True:
       
        weather_data = get_weather_data(api_key, lat, lon)
        if weather_data is None:
            break
        parsed_weather = parse_weather_data(weather_data)
        
        moisture_data = collect_moisture_data(fields)
        print(f"Moisture Data: {moisture_data}")
        
        irrigation_plan = efficient_water_allocation(moisture_data, parsed_weather, crop_water_requirement)
        print(f"Irrigation Plan: {irrigation_plan}")
        
        for field, water_allocated in irrigation_plan.items():
            print(f"Irrigating {field} with {water_allocated:.2f} units of water.")
            time.sleep(2)  
        time.sleep(3600) 

if __name__ == "__main__":
    irrigation_system(API_KEY, LAT, LON, fields)
