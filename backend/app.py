from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from bs4 import BeautifulSoup  # Add this import for web scraping
from sklearn.ensemble import RandomForestClassifier
import numpy as np
import pandas as pd

app = Flask(__name__)
CORS(app)  # Allow cross-origin requests if frontend is separate

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Soil(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    ph = db.Column(db.Float)
    nutrients = db.Column(db.String(255))
    texture = db.Column(db.String(120))
    region = db.Column(db.String(120))
    description = db.Column(db.Text)

class Crop(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    type = db.Column(db.String(50))  # fruit, vegetable, flower, leafy, etc.
    ideal_ph = db.Column(db.String(30))
    ideal_soil = db.Column(db.String(120))
    ideal_temp = db.Column(db.String(30))
    ideal_humidity = db.Column(db.String(30))
    ideal_rainfall = db.Column(db.String(30))
    description = db.Column(db.Text)

# Dummy rule-based crop suitability data (you can replace with ML model logic)
suitable_crops = {
    "rice": {
        "temp": (20, 35), "humidity": (60, 90), "ideal_ph": (5.5, 7.0), "required_co2": "350-450 ppm", "required_water_percentage": "High (standing water)",
        "N": (80, 120), "P": (30, 50), "K": (30, 50), "sand": (15, 30), "silt": (30, 50), "clay": (20, 40), "rainfall": (1200, 1500), "sunlight": (6, 8)
    },
    "wheat": {
        "temp": (10, 25), "humidity": (50, 70), "ideal_ph": (6.0, 7.5), "required_co2": "300-400 ppm", "required_water_percentage": "Moderate",
        "N": (60, 90), "P": (20, 40), "K": (20, 40), "sand": (20, 40), "silt": (30, 50), "clay": (20, 40), "rainfall": (500, 1000), "sunlight": (6, 8)
    },
    "tomato": {
        "temp": (18, 27), "humidity": (50, 70), "ideal_ph": (6.0, 7.0), "required_co2": "300-400 ppm", "required_water_percentage": "Moderate",
        "N": (80, 120), "P": (40, 60), "K": (40, 60), "sand": (30, 50), "silt": (20, 40), "clay": (10, 30), "rainfall": (600, 800), "sunlight": (6, 8)
    },
    "cotton": {"temp": (25, 40), "humidity": (50, 80), "ideal_ph": (6.0, 8.0), "required_co2": "350-450 ppm", "required_water_percentage": "Moderate to Low"},
    "maize": {"temp": (18, 27), "humidity": (50, 80), "ideal_ph": (5.8, 7.2), "required_co2": "300-400 ppm", "required_water_percentage": "Moderate"},
    "sugarcane": {"temp": (21, 35), "humidity": (70, 85), "ideal_ph": (6.0, 7.5), "required_co2": "350-450 ppm", "required_water_percentage": "High"},
    "millet": {"temp": (20, 30), "humidity": (40, 60), "ideal_ph": (6.0, 7.0), "required_co2": "300-400 ppm", "required_water_percentage": "Low"},
    "banana": {"temp": (20, 35), "humidity": (75, 85), "ideal_ph": (6.0, 7.5), "required_co2": "350-450 ppm", "required_water_percentage": "High"},
    "carrot": {"temp": (16, 22), "humidity": (60, 70), "ideal_ph": (6.0, 6.8), "required_co2": "300-400 ppm", "required_water_percentage": "Moderate"},
    "mango": {"temp": (24, 30), "humidity": (50, 60), "ideal_ph": (5.5, 7.5), "required_co2": "350-450 ppm", "required_water_percentage": "Moderate"},
    "coffee": {"temp": (15, 28), "humidity": (70, 90), "ideal_ph": (6.0, 6.5), "required_co2": "300-400 ppm", "required_water_percentage": "High"},
    "tea": {"temp": (13, 30), "humidity": (70, 90), "ideal_ph": (4.5, 6.0), "required_co2": "300-400 ppm", "required_water_percentage": "High"},
    "coconut": {"temp": (27, 32), "humidity": (70, 80), "ideal_ph": (5.0, 8.0), "required_co2": "350-450 ppm", "required_water_percentage": "High"},
    "jowar": {"temp": (25, 35), "humidity": (40, 60), "ideal_ph": (6.0, 8.0), "required_co2": "300-400 ppm", "required_water_percentage": "Low"},
    "bajra": {"temp": (25, 35), "humidity": (30, 50), "ideal_ph": (6.0, 8.0), "required_co2": "300-400 ppm", "required_water_percentage": "Very Low"},
    # Added fruits and vegetables
    "watermelon": {"temp": (22, 35), "humidity": (60, 80), "ideal_ph": (6.0, 7.5), "required_co2": "350-450 ppm", "required_water_percentage": "High"},
    "apple": {"temp": (18, 24), "humidity": (50, 80), "ideal_ph": (5.5, 6.5), "required_co2": "300-400 ppm", "required_water_percentage": "Moderate"},
    "orange": {"temp": (13, 37), "humidity": (50, 70), "ideal_ph": (5.5, 6.5), "required_co2": "300-400 ppm", "required_water_percentage": "Moderate"},
    "potato": {"temp": (15, 20), "humidity": (60, 80), "ideal_ph": (5.0, 6.5), "required_co2": "300-400 ppm", "required_water_percentage": "Moderate"},
    "onion": {"temp": (13, 24), "humidity": (60, 70), "ideal_ph": (6.0, 7.0), "required_co2": "300-400 ppm", "required_water_percentage": "Moderate"},
    "spinach": {"temp": (10, 24), "humidity": (60, 80), "ideal_ph": (6.5, 7.5), "required_co2": "300-400 ppm", "required_water_percentage": "Moderate"},
    "cabbage": {"temp": (15, 21), "humidity": (60, 80), "ideal_ph": (6.0, 7.5), "required_co2": "300-400 ppm", "required_water_percentage": "Moderate"},
    "brinjal": {"temp": (21, 30), "humidity": (60, 70), "ideal_ph": (5.5, 6.5), "required_co2": "300-400 ppm", "required_water_percentage": "Moderate"},
    "chili": {"temp": (20, 30), "humidity": (60, 70), "ideal_ph": (6.0, 7.0), "required_co2": "300-400 ppm", "required_water_percentage": "Moderate"},
    "grape": {"temp": (15, 40), "humidity": (50, 60), "ideal_ph": (6.5, 7.5), "required_co2": "300-400 ppm", "required_water_percentage": "Low"},
    "papaya": {"temp": (21, 33), "humidity": (60, 85), "ideal_ph": (6.0, 6.5), "required_co2": "350-450 ppm", "required_water_percentage": "High"},
    "pomegranate": {"temp": (25, 35), "humidity": (50, 60), "ideal_ph": (5.5, 7.0), "required_co2": "300-400 ppm", "required_water_percentage": "Low"},
    "peach": {"temp": (20, 30), "humidity": (50, 70), "ideal_ph": (6.0, 7.0), "required_co2": "300-400 ppm", "required_water_percentage": "Moderate"},
    "pear": {"temp": (13, 24), "humidity": (50, 70), "ideal_ph": (6.0, 7.5), "required_co2": "300-400 ppm", "required_water_percentage": "Moderate"},
    "lettuce": {"temp": (7, 24), "humidity": (60, 80), "ideal_ph": (6.0, 7.0), "required_co2": "300-400 ppm", "required_water_percentage": "Moderate"},
    "cucumber": {"temp": (18, 24), "humidity": (60, 80), "ideal_ph": (5.5, 7.0), "required_co2": "300-400 ppm", "required_water_percentage": "High"},
    "pumpkin": {"temp": (18, 27), "humidity": (60, 80), "ideal_ph": (6.0, 7.5), "required_co2": "300-400 ppm", "required_water_percentage": "Moderate"}
}

# ML Model for Soil Suitability Prediction
def generate_training_data():
    data = []
    labels = []
    for crop, params in suitable_crops.items():
        # Generate multiple samples per crop
        for _ in range(100):  # Generate 100 samples per crop
            sample = {}
            label = 1  # Suitable
            for param in ['sand', 'silt', 'clay', 'N', 'P', 'K', 'rainfall']:
                if param in params:
                    min_val, max_val = params[param]
                    val = np.random.uniform(min_val, max_val)
                    sample[param] = val
                else:
                    # Default values
                    defaults = {'sand': (20, 40), 'silt': (20, 50), 'clay': (10, 40), 'N': (60, 120), 'P': (20, 60), 'K': (20, 60), 'rainfall': (500, 1500)}
                    min_val, max_val = defaults[param]
                    val = np.random.uniform(min_val, max_val)
                    sample[param] = val
            data.append(sample)
            labels.append(label)

            # Generate unsuitable samples
            unsuitable_sample = {}
            label = 0
            for param in ['sand', 'silt', 'clay', 'N', 'P', 'K', 'rainfall']:
                if param in params:
                    min_val, max_val = params[param]
                    # Generate outside range
                    if np.random.random() > 0.5:
                        val = np.random.uniform(min_val - 10, min_val - 1) if min_val > 0 else np.random.uniform(0, min_val)
                    else:
                        val = np.random.uniform(max_val + 1, max_val + 10)
                    unsuitable_sample[param] = val
                else:
                    defaults = {'sand': (20, 40), 'silt': (20, 50), 'clay': (10, 40), 'N': (60, 120), 'P': (20, 60), 'K': (20, 60), 'rainfall': (500, 1500)}
                    min_val, max_val = defaults[param]
                    if np.random.random() > 0.5:
                        val = np.random.uniform(min_val - 10, min_val - 1) if min_val > 0 else np.random.uniform(0, min_val)
                    else:
                        val = np.random.uniform(max_val + 1, max_val + 10)
                    unsuitable_sample[param] = val
            data.append(unsuitable_sample)
            labels.append(label)
    return pd.DataFrame(data), labels

# Train the model
df, labels = generate_training_data()
X = df[['sand', 'silt', 'clay', 'N', 'P', 'K', 'rainfall']]
y = labels
rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
rf_model.fit(X, y)

@app.route("/")
def home():
    
    return "Crop Suitability Prediction API is running!"

@app.route("/check_crop_suitability", methods=["POST"])
def check_crop_suitability():
    try:
        data = request.get_json()
        crop = data.get("crop", "").lower()
        temperature = float(data.get("temperature", 0))
        humidity = float(data.get("humidity", 0))
        ph = data.get("ph")
        ph = float(ph) if ph is not None and ph != "" else None
        N = data.get("N"); N = float(N) if N not in (None, "") else None
        P = data.get("P"); P = float(P) if P not in (None, "") else None
        K = data.get("K"); K = float(K) if K not in (None, "") else None
        sand = data.get("sand"); sand = float(sand) if sand not in (None, "") else None
        silt = data.get("silt"); silt = float(silt) if silt not in (None, "") else None
        clay = data.get("clay"); clay = float(clay) if clay not in (None, "") else None
        rainfall = data.get("rainfall"); rainfall = float(rainfall) if rainfall not in (None, "") else None
        sunlight = data.get("sunlight"); sunlight = float(sunlight) if sunlight not in (None, "") else None

        # Helper for scoring
        def param_score(val, ideal, weight):
            if val is None or ideal is None or ideal[0] == "N/A":
                return 0, False
            ok = ideal[0] <= val <= ideal[1]
            return (weight if ok else 0), ok

        # If crop is in local DB, use it
        if crop in suitable_crops:
            crop_data = suitable_crops[crop]
            temp_range = crop_data.get("temp", ("N/A", "N/A"))
            humidity_range = crop_data.get("humidity", ("N/A", "N/A"))
            ideal_ph_range = crop_data.get("ideal_ph", ("N/A", "N/A"))
            N_range = crop_data.get("N", ("N/A", "N/A"))
            P_range = crop_data.get("P", ("N/A", "N/A"))
            K_range = crop_data.get("K", ("N/A", "N/A"))
            sand_range = crop_data.get("sand", ("N/A", "N/A"))
            silt_range = crop_data.get("silt", ("N/A", "N/A"))
            clay_range = crop_data.get("clay", ("N/A", "N/A"))
            rainfall_range = crop_data.get("rainfall", ("N/A", "N/A"))
            sunlight_range = crop_data.get("sunlight", ("N/A", "N/A"))
            required_co2 = crop_data.get("required_co2", "N/A")
            required_water = crop_data.get("required_water_percentage", "N/A")

            # Weights for scoring
            weights = {
                "temperature": 1, "humidity": 1, "ph": 1, "N": 0.5, "P": 0.5, "K": 0.5,
                "sand": 0.5, "silt": 0.5, "clay": 0.5, "rainfall": 1, "sunlight": 1
            }
            total_weight = sum(weights.values())
            score = 0
            # Always include all parameters, even if missing ideal ranges
            all_params = [
                ("temperature", temperature, temp_range, "°C"),
                ("humidity", humidity, humidity_range, "%"),
                ("ph", ph, ideal_ph_range, ""),
                ("N", N, N_range, "kg/ha"),
                ("P", P, P_range, "kg/ha"),
                ("K", K, K_range, "kg/ha"),
                ("sand", sand, sand_range, "%"),
                ("silt", silt, silt_range, "%"),
                ("clay", clay, clay_range, "%"),
                ("rainfall", rainfall, rainfall_range, "mm"),
                ("sunlight", sunlight, sunlight_range, "hours/day")
            ]
            parameters = {}
            used_weights = 0
            score = 0
            for key, val, ideal, unit in all_params:
                if ideal[0] != "N/A":
                    w = weights.get(key, 1)
                    used_weights += w
                    s, ok = param_score(val, ideal, w)
                else:
                    ok = None
                    w = 0
                    s = 0
                score += s
                parameters[key] = {
                    "value": val,
                    "ideal_range": list(ideal) if ideal[0] != "N/A" else None,
                    "unit": unit,
                    "suitable": ok if val is not None and ideal[0] != "N/A" else None
                }
            suitability_score = round((score / used_weights) * 100, 2) if used_weights > 0 else 0
            # Recalculate failed for message
            failed = [k.capitalize() for k, v in parameters.items() if v["suitable"] is False]
            if not failed:
                result = "Suitable"
                message = f"All parameters are within the ideal range for {crop.capitalize()}."
            else:
                result = "Not Suitable"
                message = f"{', '.join(failed)} {'is' if len(failed)==1 else 'are'} out of the ideal range for {crop.capitalize()}."

            # Suggest best crops for given conditions
            suggestions = []
            for c, cdata in suitable_crops.items():
                s = 0
                # Use same scoring logic for each crop
                s += param_score(temperature, cdata.get("temp", ("N/A", "N/A")), weights["temperature"])[0]
                s += param_score(humidity, cdata.get("humidity", ("N/A", "N/A")), weights["humidity"])[0]
                s += param_score(ph, cdata.get("ideal_ph", ("N/A", "N/A")), weights["ph"])[0]
                s += param_score(N, cdata.get("N", ("N/A", "N/A")), weights["N"])[0]
                s += param_score(P, cdata.get("P", ("N/A", "N/A")), weights["P"])[0]
                s += param_score(K, cdata.get("K", ("N/A", "N/A")), weights["K"])[0]
                s += param_score(sand, cdata.get("sand", ("N/A", "N/A")), weights["sand"])[0]
                s += param_score(silt, cdata.get("silt", ("N/A", "N/A")), weights["silt"])[0]
                s += param_score(clay, cdata.get("clay", ("N/A", "N/A")), weights["clay"])[0]
                s += param_score(rainfall, cdata.get("rainfall", ("N/A", "N/A")), weights["rainfall"])[0]
                s += param_score(sunlight, cdata.get("sunlight", ("N/A", "N/A")), weights["sunlight"])[0]
                suggestions.append((c.capitalize(), round((s / total_weight) * 100, 2)))
            suggestions = sorted(suggestions, key=lambda x: x[1], reverse=True)[:3]

            # Weather suitability
            weather_suitable = True
            weather_message = ""
            if temp_range[0] != "N/A" and humidity_range[0] != "N/A":
                temp_ok = temp_range[0] <= temperature <= temp_range[1]
                humidity_ok = humidity_range[0] <= humidity <= humidity_range[1]
                if temp_ok and humidity_ok:
                    weather_message = "Weather conditions are suitable for this crop."
                else:
                    weather_suitable = False
                    weather_message = "Weather conditions are not suitable. "
                    if not temp_ok:
                        weather_message += f"Temperature out of range ({temp_range[0]}-{temp_range[1]}°C). "
                    if not humidity_ok:
                        weather_message += f"Humidity out of range ({humidity_range[0]}-{humidity_range[1]}%). "
            else:
                weather_message = "Weather suitability data not available."

            return jsonify({
                "result": result,
                "message": message,
                "crop": crop.capitalize(),
                "parameters": parameters,
                "suitability_score": suitability_score,
                "suggestions": suggestions,
                "required_co2": required_co2,
                "required_water_percentage": required_water,
                "weather_suitability": weather_message
            })

        # If crop is not in local DB, try to scrape FAO Crop Information
        # Example: https://www.fao.org/land-water/databases-and-software/crop-information/en
        import re
        base_url = "https://www.fao.org/land-water/databases-and-software/crop-information/en"
        crop_url = None
        try:
            # Try to find the crop in the FAO crop list page
            resp = requests.get(base_url, timeout=10)
            soup = BeautifulSoup(resp.text, "html.parser")
            links = soup.find_all("a", href=True)
            for link in links:
                if crop in link.text.lower():
                    crop_url = "https://www.fao.org" + link['href']
                    break
        except Exception as e:
            crop_url = None

        requirements = {}
        if crop_url:
            try:
                resp = requests.get(crop_url, timeout=10)
                soup = BeautifulSoup(resp.text, "html.parser")
                # Try to extract requirements (temperature, humidity, pH, etc.)
                text = soup.get_text(separator="\n")
                # Use regex to find temperature, humidity, pH ranges
                temp_match = re.search(r"Temperature.*?(\d+)[^\d]+(\d+)[^\d]+°?C", text, re.IGNORECASE)
                humidity_match = re.search(r"Humidity.*?(\d+)[^\d]+(\d+)[^\d]+%", text, re.IGNORECASE)
                ph_match = re.search(r"pH.*?(\d+\.?\d*)[^\d]+(\d+\.?\d*)", text, re.IGNORECASE)
                if temp_match:
                    requirements["temperature"] = (float(temp_match.group(1)), float(temp_match.group(2)))
                if humidity_match:
                    requirements["humidity"] = (float(humidity_match.group(1)), float(humidity_match.group(2)))
                if ph_match:
                    requirements["ph"] = (float(ph_match.group(1)), float(ph_match.group(2)))
            except Exception as e:
                pass

        # If requirements found, check suitability
        if requirements.get("temperature") and requirements.get("humidity"):
            temp_range = requirements["temperature"]
            humidity_range = requirements["humidity"]
            is_temp_ok = temp_range[0] <= temperature <= temp_range[1]
            is_humidity_ok = humidity_range[0] <= humidity <= humidity_range[1]
            if is_temp_ok and is_humidity_ok:
                result = "Suitable"
                message = f"The current temperature ({temperature}°C) and humidity ({humidity}%) are ideal for {crop.capitalize()}."
            else:
                result = "Not Suitable"
                reasons = []
                if not is_temp_ok:
                    reasons.append(f"Temperature is out of range. Ideal: {temp_range[0]}–{temp_range[1]}°C, Current: {temperature}°C.")
                if not is_humidity_ok:
                    reasons.append(f"Humidity is out of range. Ideal: {humidity_range[0]}–{humidity_range[1]}%, Current: {humidity}%.")
                message = f"Advice: {', '.join(reasons)} Consider choosing a crop better suited to the current conditions."
            return jsonify({
                "result": result,
                "message": message,
                "crop": crop.capitalize(),
                "temperature": temperature,
                "humidity": humidity,
                "ideal_temperature": f"{temp_range[0]}–{temp_range[1]}°C",
                "ideal_humidity": f"{humidity_range[0]}–{humidity_range[1]}%",
                "ideal_ph": f"{requirements['ph'][0]}–{requirements['ph'][1]}" if requirements.get('ph') else "N/A",
                "required_co2": "N/A",
                "required_water_percentage": "N/A"
            })
        else:
            return jsonify({
                "result": "No suitability data available for this crop.",
                "message": f"No detailed requirements found for {crop.capitalize()}. Please consult local agricultural resources.",
                "crop": crop.capitalize(),
                "temperature": temperature,
                "humidity": humidity,
                "ideal_temperature": "N/A",
                "ideal_humidity": "N/A",
                "ideal_ph": "N/A",
                "required_co2": "N/A",
                "required_water_percentage": "N/A"
            })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Dummy weather endpoint
@app.route('/get_weather')
def get_weather():
    return jsonify({"temperature": 29, "humidity": 70})

import math

def haversine(lat1, lon1, lat2, lon2):
    # Calculate the great circle distance between two points on the earth (specified in decimal degrees)
    R = 6371  # Radius of earth in kilometers
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2) * math.sin(dlat/2) + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2) * math.sin(dlon/2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    distance = R * c
    return distance

@app.route('/get_water_bodies_old', methods=['POST'])
def get_water_bodies_old():
    data = request.get_json()
    lat = data.get('lat')
    lon = data.get('lon')
    radius = data.get('radius', 10000)  # 10 km default

    if not lat or not lon:
        return jsonify({'error': 'Latitude and longitude are required.'}), 400

    try:
        # Overpass API query for water bodies within radius
        overpass_url = "https://overpass-api.de/api/interpreter"
        query = f"""
        [out:json];
        (
          way(around:{radius},{lat},{lon})["natural"="water"];
          node(around:{radius},{lat},{lon})["natural"="water"];
          way(around:{radius},{lat},{lon})["waterway"];
          node(around:{radius},{lat},{lon})["waterway"];
        );
        out body geom;
        """
        response = requests.post(overpass_url, data={'data': query}, timeout=30)
        if response.status_code != 200:
            return jsonify({'water_bodies': []})

        data = response.json()
        water_bodies = []

        for element in data.get('elements', []):
            name = element.get('tags', {}).get('name', 'Unnamed Water Body')
            type_ = element.get('tags', {}).get('natural', element.get('tags', {}).get('waterway', 'water'))
            lat_wb = None
            lon_wb = None

            if element['type'] == 'node':
                lat_wb = element.get('lat')
                lon_wb = element.get('lon')
            elif element['type'] == 'way':
                # Calculate centroid of way nodes
                nodes = element.get('geometry', [])
                if nodes:
                    lat_sum = sum(node['lat'] for node in nodes)
                    lon_sum = sum(node['lon'] for node in nodes)
                    lat_wb = lat_sum / len(nodes)
                    lon_wb = lon_sum / len(nodes)

            if lat_wb is not None and lon_wb is not None:
                dist = haversine(lat, lon, lat_wb, lon_wb)
                water_bodies.append({'name': name, 'type': type_, 'distance': dist})

        # Remove duplicates based on name and type, keep closest
        unique_water_bodies = {}
        for wb in water_bodies:
            key = (wb['name'], wb['type'])
            if key not in unique_water_bodies or wb['distance'] < unique_water_bodies[key]['distance']:
                unique_water_bodies[key] = wb

        # Sort by distance and limit to 10
        sorted_water_bodies = sorted(unique_water_bodies.values(), key=lambda x: x['distance'])[:10]

        return jsonify({'water_bodies': sorted_water_bodies})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/check_soil_suitability', methods=['POST'])
def check_soil_suitability():
    data = request.get_json()
    crop = data.get('crop', '').lower()
    sand = data.get('sand'); sand = float(sand) if sand not in (None, "") else None
    silt = data.get('silt'); silt = float(silt) if silt not in (None, "") else None
    clay = data.get('clay'); clay = float(clay) if clay not in (None, "") else None
    N = data.get('N'); N = float(N) if N not in (None, "") else None
    P = data.get('P'); P = float(P) if P not in (None, "") else None
    K = data.get('K'); K = float(K) if K not in (None, "") else None
    rainfall = data.get('rainfall'); rainfall = float(rainfall) if rainfall not in (None, "") else None
    lat = data.get('lat'); lat = float(lat) if lat not in (None, "") else None
    lon = data.get('lon'); lon = float(lon) if lon not in (None, "") else None

    # Require all fields
    required_fields = [crop, sand, silt, clay]
    if any(x is None for x in required_fields):
        return jsonify({
            "message": "Please fill in all required fields (crop, sand, silt, clay, etc.) to predict soil suitability.",
            "ph_details": "",
            "ph": None,
            "ph_suitable": None
        })

    # Normalize sand, silt, clay to sum to 100
    total = sand + silt + clay
    if total > 0:
        sand = sand / total * 100
        silt = silt / total * 100
        clay = clay / total * 100

    # Get crop name and ideal parameters
    crop_name = crop.capitalize()
    crop_ideal = suitable_crops.get(crop, None)
    # Default ranges if not found
    default_ranges = {
        "sand": (20, 40), "silt": (20, 50), "clay": (10, 40),
        "N": (60, 120), "P": (20, 60), "K": (20, 60), "rainfall": (500, 1500)
    }
    param_units = {
        "sand": "%", "silt": "%", "clay": "%", "N": "kg/ha", "P": "kg/ha", "K": "kg/ha", "rainfall": "mm"
    }
    ideal_params = {}
    for param in ["sand", "silt", "clay", "N", "P", "K", "rainfall"]:
        if crop_ideal and param in crop_ideal and crop_ideal[param]:
            ideal_params[param] = crop_ideal[param]
        else:
            ideal_params[param] = default_ranges[param]

    # Soil type classifier
    def classify_soil_texture(sand, silt, clay):
        if sand is None or silt is None or clay is None:
            return None
        if clay > 40 and sand < 45 and silt < 40:
            return "Clay"
        if clay >= 27 and clay <= 40 and sand <= 20:
            return "Clay Loam"
        if clay >= 20 and clay < 27 and sand <= 52 and silt >= 28 and silt < 50:
            return "Loam"
        if sand >= 70 and clay < 15 and silt < 30:
            return "Sand"
        if sand >= 52 and silt >= 7 and silt < 50 and clay >= 7 and clay < 20:
            return "Sandy Loam"
        if silt >= 50 and clay >= 12 and clay < 27:
            return "Silt Loam"
        if silt >= 80 and clay < 12:
            return "Silt"
        if sand >= 43 and sand < 85 and clay >= 7 and clay < 20 and silt >= 0 and silt < 50:
            return "Loamy Sand"
        return "Loam"

    user_soil_class = classify_soil_texture(sand, silt, clay)
    soil_name = user_soil_class

    # Parameter status and advice
    param_status = {}
    status_emoji = {"low": "⬇️", "ok": "✅", "high": "⬆️"}
    status_advice = {
        "low": "Too low. Consider increasing this value for optimal crop growth.",
        "ok": "Perfect! This value is within the ideal range.",
        "high": "Too high. Consider reducing this value for optimal crop growth."
    }
    suitable = True
    details = []
    for param in ["sand", "silt", "clay", "N", "P", "K", "rainfall"]:
        val = locals().get(param, None)
        ideal = ideal_params[param]
        unit = param_units[param]
        if val is not None and ideal is not None:
            if val < ideal[0]:
                status = "low"
                suitable = False
            elif val > ideal[1]:
                status = "high"
                suitable = False
            else:
                status = "ok"
            param_status[param] = {
                "value": val,
                "ideal_range": list(ideal),
                "unit": unit,
                "status": status,
                "emoji": status_emoji[status],
                "advice": status_advice[status]
            }
            if status != "ok":
                details.append(f"{param.capitalize()} {status_emoji[status]} ({val}{unit}) not in ideal range {ideal}{unit}")
        else:
            param_status[param] = {
                "value": val,
                "ideal_range": None,
                "unit": unit,
                "status": "unknown",
                "emoji": "❓",
                "advice": "No ideal range available."
            }

    # Advice message
    advice = ""
    if not suitable:
        advice = "Some parameters are not in the ideal range. Please refer to the suggestions above."
    else:
        advice = "All parameters are within the ideal range. Great job!"

    suitability_msg = "Suitable for this crop!" if suitable else "Not suitable for this crop. " + "; ".join(details)

    # Find nearest water body
    nearest_water_body = "N/A"
    if lat and lon:
        try:
            # Use OpenStreetMap Nominatim for reverse geocoding to find nearby water bodies
            nominatim_url = f"https://nominatim.openstreetmap.org/reverse?format=json&lat={lat}&lon={lon}&zoom=10&addressdetails=1"
            response = requests.get(nominatim_url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if 'address' in data:
                    address = data['address']
                    if 'waterway' in address:
                        nearest_water_body = address['waterway']
                    elif 'natural' in address and address['natural'] == 'water':
                        nearest_water_body = "Lake/River"
                    elif 'place' in address:
                        nearest_water_body = f"Near {address['place']}"
                    else:
                        nearest_water_body = "No major water body nearby"
                else:
                    nearest_water_body = "Unable to determine"
            else:
                nearest_water_body = "API unavailable"
        except Exception as e:
            nearest_water_body = "Error fetching data"

    return jsonify({
        "message": suitability_msg,
        "suitable": suitable,
        "crop_name": crop_name,
        "soil_name": soil_name,
        "parameters": param_status,
        "advice": advice,
        "nearest_water_body": nearest_water_body
    })

@app.route('/forgot-password', methods=['POST'])
def forgot_password():
    data = request.get_json()
    email = data.get('email')
    if not email:
        return jsonify({'error': 'Email is required.'}), 400
    # Here you would normally check if the email exists and send a reset link
    # For now, just return a generic message
    return jsonify({'message': 'If this email exists in our system, a password reset link has been sent.'})

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    if not email or not password:
        return jsonify({'error': 'Email and password are required.'}), 400
    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email already registered.'}), 400
    user = User(email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return jsonify({'message': 'User registered successfully.'})

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    if not email or not password:
        return jsonify({'error': 'Email and password are required.'}), 400
    user = User.query.filter_by(email=email).first()
    if user and user.check_password(password):
        return jsonify({'message': 'Login successful.'})
    else:
        return jsonify({'error': 'Invalid email or password.'}), 401

@app.route('/reset-password', methods=['POST'])
def reset_password():
    data = request.get_json()
    email = data.get('email')
    new_password = data.get('new_password')
    if not email or not new_password:
        return jsonify({'error': 'Email and new password are required.'}), 400
    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({'error': 'No user found with this email.'}), 404
    user.set_password(new_password)
    db.session.commit()
    return jsonify({'message': 'Password reset successful. You can now log in with your new password.'})

# --- SOIL CRUD API ---
from sqlalchemy import or_

@app.route('/soils', methods=['GET'])
def get_soils():
    query = request.args.get('q', '')
    if query:
        soils = Soil.query.filter(
            or_(Soil.name.ilike(f'%{query}%'),
                Soil.nutrients.ilike(f'%{query}%'),
                Soil.texture.ilike(f'%{query}%'),
                Soil.region.ilike(f'%{query}%'),
                Soil.description.ilike(f'%{query}%'))
        ).all()
    else:
        soils = Soil.query.all()
    return jsonify([{
        'id': s.id,
        'name': s.name,
        'ph': s.ph,
        'nutrients': s.nutrients,
        'texture': s.texture,
        'region': s.region,
        'description': s.description
    } for s in soils])

@app.route('/soils/<int:soil_id>', methods=['GET'])
def get_soil(soil_id):
    s = Soil.query.get_or_404(soil_id)
    return jsonify({
        'id': s.id,
        'name': s.name,
        'ph': s.ph,
        'nutrients': s.nutrients,
        'texture': s.texture,
        'region': s.region,
        'description': s.description
    })

@app.route('/soils', methods=['POST'])
def add_soil():
    data = request.get_json()
    s = Soil(
        name=data.get('name'),
        ph=data.get('ph'),
        nutrients=data.get('nutrients'),
        texture=data.get('texture'),
        region=data.get('region'),
        description=data.get('description')
    )
    db.session.add(s)
    db.session.commit()
    return jsonify({'message': 'Soil added successfully.', 'id': s.id}), 201

@app.route('/soils/<int:soil_id>', methods=['PUT'])
def update_soil(soil_id):
    s = Soil.query.get_or_404(soil_id)
    data = request.get_json()
    s.name = data.get('name', s.name)
    s.ph = data.get('ph', s.ph)
    s.nutrients = data.get('nutrients', s.nutrients)
    s.texture = data.get('texture', s.texture)
    s.region = data.get('region', s.region)
    s.description = data.get('description', s.description)
    db.session.commit()
    return jsonify({'message': 'Soil updated successfully.'})

@app.route('/soils/<int:soil_id>', methods=['DELETE'])
def delete_soil(soil_id):
    s = Soil.query.get_or_404(soil_id)
    db.session.delete(s)
    db.session.commit()
    return jsonify({'message': 'Soil deleted successfully.'})

# --- CROP CRUD API ---
@app.route('/crops', methods=['GET'])
def get_crops():
    query = request.args.get('q', '')
    if query:
        crops = Crop.query.filter(
            or_(Crop.name.ilike(f'%{query}%'),
                Crop.type.ilike(f'%{query}%'),
                Crop.ideal_soil.ilike(f'%{query}%'),
                Crop.description.ilike(f'%{query}%'))
        ).all()
    else:
        crops = Crop.query.all()
    return jsonify([{
        'id': c.id,
        'name': c.name,
        'type': c.type,
        'ideal_ph': c.ideal_ph,
        'ideal_soil': c.ideal_soil,
        'ideal_temp': c.ideal_temp,
        'ideal_humidity': c.ideal_humidity,
        'ideal_rainfall': c.ideal_rainfall,
        'description': c.description
    } for c in crops])

@app.route('/crops/<int:crop_id>', methods=['GET'])
def get_crop(crop_id):
    c = Crop.query.get_or_404(crop_id)
    return jsonify({
        'id': c.id,
        'name': c.name,
        'type': c.type,
        'ideal_ph': c.ideal_ph,
        'ideal_soil': c.ideal_soil,
        'ideal_temp': c.ideal_temp,
        'ideal_humidity': c.ideal_humidity,
        'ideal_rainfall': c.ideal_rainfall,
        'description': c.description
    })

@app.route('/crops', methods=['POST'])
def add_crop():
    data = request.get_json()
    c = Crop(
        name=data.get('name'),
        type=data.get('type'),
        ideal_ph=data.get('ideal_ph'),
        ideal_soil=data.get('ideal_soil'),
        ideal_temp=data.get('ideal_temp'),
        ideal_humidity=data.get('ideal_humidity'),
        ideal_rainfall=data.get('ideal_rainfall'),
        description=data.get('description')
    )
    db.session.add(c)
    db.session.commit()
    return jsonify({'message': 'Crop added successfully.', 'id': c.id}), 201

@app.route('/crops/<int:crop_id>', methods=['PUT'])
def update_crop(crop_id):
    c = Crop.query.get_or_404(crop_id)
    data = request.get_json()
    c.name = data.get('name', c.name)
    c.type = data.get('type', c.type)
    c.ideal_ph = data.get('ideal_ph', c.ideal_ph)
    c.ideal_soil = data.get('ideal_soil', c.ideal_soil)
    c.ideal_temp = data.get('ideal_temp', c.ideal_temp)
    c.ideal_humidity = data.get('ideal_humidity', c.ideal_humidity)
    c.ideal_rainfall = data.get('ideal_rainfall', c.ideal_rainfall)
    c.description = data.get('description', c.description)
    db.session.commit()
    return jsonify({'message': 'Crop updated successfully.'})

@app.route('/crops/<int:crop_id>', methods=['DELETE'])
def delete_crop(crop_id):
    c = Crop.query.get_or_404(crop_id)
    db.session.delete(c)
    db.session.commit()
    return jsonify({'message': 'Crop deleted successfully.'})

import os

OPENCAGE_API_KEY = "0a0fe7ffc3c342d7a41f4ec5e9926f85"

@app.route('/get_water_bodies_by_location', methods=['POST'])
def get_water_bodies_by_location():
    data = request.get_json()
    location = data.get('location')
    radius = data.get('radius', 10000)  # default 10 km

    if not location:
        return jsonify({'error': 'Location is required.'}), 400

    try:
        # Geocode location using OpenCage Geocoder API
        geocode_url = f"https://api.opencagedata.com/geocode/v1/json?q={location}&key={OPENCAGE_API_KEY}&limit=1"
        geocode_resp = requests.get(geocode_url, timeout=10)
        if geocode_resp.status_code != 200:
            return jsonify({'error': 'Failed to geocode location.'}), 500
        geocode_data = geocode_resp.json()
        if not geocode_data['results']:
            return jsonify({'error': 'Location not found.'}), 404

        lat = geocode_data['results'][0]['geometry']['lat']
        lon = geocode_data['results'][0]['geometry']['lng']

        # Overpass API query for water bodies within radius
        overpass_url = "https://overpass-api.de/api/interpreter"
        query = f"""
        [out:json];
        (
          way(around:{radius},{lat},{lon})["natural"="water"];
          node(around:{radius},{lat},{lon})["natural"="water"];
          way(around:{radius},{lat},{lon})["waterway"];
          node(around:{radius},{lat},{lon})["waterway"];
        );
        out body geom;
        """
        response = requests.post(overpass_url, data={'data': query}, timeout=30)
        if response.status_code != 200:
            return jsonify({'water_bodies': []})

        data = response.json()
        water_bodies = []

        for element in data.get('elements', []):
            name = element.get('tags', {}).get('name', 'Unnamed Water Body')
            type_ = element.get('tags', {}).get('natural', element.get('tags', {}).get('waterway', 'water'))
            lat_wb = None
            lon_wb = None

            if element['type'] == 'node':
                lat_wb = element.get('lat')
                lon_wb = element.get('lon')
            elif element['type'] == 'way':
                # Calculate centroid of way nodes
                nodes = element.get('geometry', [])
                if nodes:
                    lat_sum = sum(node['lat'] for node in nodes)
                    lon_sum = sum(node['lon'] for node in nodes)
                    lat_wb = lat_sum / len(nodes)
                    lon_wb = lon_sum / len(nodes)

            if lat_wb is not None and lon_wb is not None:
                dist = haversine(lat, lon, lat_wb, lon_wb)
                water_bodies.append({'name': name, 'type': type_, 'distance': dist})

        # Remove duplicates based on name and type, keep closest
        unique_water_bodies = {}
        for wb in water_bodies:
            key = (wb['name'], wb['type'])
            if key not in unique_water_bodies or wb['distance'] < unique_water_bodies[key]['distance']:
                unique_water_bodies[key] = wb

        # Sort by distance and limit to 10
        sorted_water_bodies = sorted(unique_water_bodies.values(), key=lambda x: x['distance'])[:10]

        return jsonify({'water_bodies': sorted_water_bodies, 'location_coords': {'lat': lat, 'lon': lon}})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    # Add this to your existing app.py

from flask import request, jsonify

# Example static water body data (replace with real data if needed)
WATER_BODIES = [
    {"name": "River Vaigai", "type": "River", "lat": 9.9252, "lon": 78.1198},
    {"name": "Lake Periyar", "type": "Lake", "lat": 9.8500, "lon": 77.2333},
    {"name": "Reservoir Amaravathi", "type": "Reservoir", "lat": 10.3667, "lon": 77.6333}
]

from math import radians, cos, sin, asin, sqrt

def haversine(lat1, lon1, lat2, lon2):
    # Calculate the great circle distance between two points on the earth (km)
    R = 6371  # Earth radius in km
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    return R * c

@app.route('/get_water_bodies', methods=['POST'])
def get_water_bodies():
    data = request.get_json()
    lat = float(data.get('lat'))
    lon = float(data.get('lon'))
    radius = float(data.get('radius_km', 10))

    found = []
    for wb in WATER_BODIES:
        dist = haversine(lat, lon, wb['lat'], wb['lon'])
        if dist <= radius:
            wb_copy = wb.copy()
            wb_copy['distance'] = dist
            found.append(wb_copy)

    found.sort(key=lambda x: x['distance'])
    return jsonify(found)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
