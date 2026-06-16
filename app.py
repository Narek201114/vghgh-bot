import os
import requests
from flask import Flask, jsonify, render_template

app = Flask(__name__)

IMAGE_FOLDER = r"C:\Users\user\Desktop\python_projects\images"
ALLOWED_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp'}

# --- ԱՅՍՏԵՂ Է ՆՈՐ ԵՂԱՆԱԿԻ ԷՋԸ ---
@app.route('/weather', methods=['GET'])
def show_weather():
    # Օգտագործում ենք Open-Meteo անվճար API-ն Երևանի համար
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": 40.1792,
        "longitude": 44.5152,
        "current_weather": True
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        current = data["current_weather"]
        
        # Փոխանցում ենք API-ից ստացված տվյալները HTML էջին
        return render_template(
            'weather.html', 
            temp=current['temperature'], 
            wind_speed=current['windspeed'],
            weather_code=current['weathercode']
        )
    except Exception as e:
        return f"Չհաջողվեց ստանալ եղանակի տվյալները: {e}", 500


# (Քո նախորդ նկարների API հասցեները մնում են նույնը)
@app.route('/api/images', methods=['POST'])
def get_images():
    if not os.path.exists(IMAGE_FOLDER):
        return jsonify({"error": "Թղթապանակը չի գտնվել:"}), 404
    image_list = [f for f in os.listdir(IMAGE_FOLDER) if os.path.splitext(f)[1].lower() in ALLOWED_EXTENSIONS]
    return jsonify({"status": "success", "images": image_list})

if __name__ == '__main__':
    app.run(debug=True, port=5000)