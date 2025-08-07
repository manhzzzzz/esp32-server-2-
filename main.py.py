from flask import Flask, request
import requests
import base64
import os

app = Flask(__name__)

# API Key của FPT.AI (nên lưu trong biến môi trường)
FPT_API_URL = "https://api.fpt.ai/hmi/asr/v1/"
FPT_API_KEY = os.environ.get("FPT_API_KEY", "BpR2****************************")  # Thay bằng biến môi trường

# Định nghĩa các mức tốc độ quạt (PWM values: 0-255)
FAN_SPEEDS = {
    'off': 0,
    'level1': 85,  # Mức 1: ~33% tốc độ
    'level2': 170, # Mức 2: ~66% tốc độ
    'level3': 255  # Mức 3: 100% tốc độ
}

@app.route('/audio', methods=['POST'])
def process_audio():
    # Nhận dữ liệu thô từ ESP32
    audio_data = request.get_data()
    audio_base64 = base64.b64encode(audio_data).decode('utf-8')
    
    # Gửi dữ liệu base64 đến FPT.AI API
    headers = {"api_key": FPT_API_KEY, "Content-Type": "application/json"}
    payload = {"audio": audio_base64, "language": "vi-VN", "sampleRate": 16000}
    response = requests.post(FPT_API_URL, headers=headers, json=payload)

    # Xử lý phản hồi
    if response.status_code == 200:
        result = response.json()
        command = result.get("hypotheses", [{}])[0].get("utterance", "").lower()
        print("Recognized: ", command)
        if "mức 1" in command or "cap 1" in command:
            return {'command': 'level1', 'message': 'Quạt đang chạy ở mức 1'}
        elif "mức 2" in command or "cap 2" in command:
            return {'command': 'level2', 'message': 'Quạt đang chạy ở mức 2'}
        elif "mức 3" in command or "cap 3" in command:
            return {'command': 'level3', 'message': 'Quạt đang chạy ở mức 3'}
        elif "tắt quạt" in command or "tat quat" in command:
            return {'command': 'fan_off', 'message': 'Quạt đang tắt'}
        return {'message': 'Lệnh không đúng'}
    else:
        print("Error:", response.text)
        return {'message': 'Lỗi nhận diện'}

@app.route('/command', methods=['POST'])
def process_command():
    # Nhận lệnh trực tiếp từ ESP32 (dùng khi thử nghiệm)
    data = request.get_json()
    command = data.get('command', '').lower()

    if command == 'level1':
        return {'message': 'Quạt đang chạy ở mức 1'}
    elif command == 'level2':
        return {'message': 'Quạt đang chạy ở mức 2'}
    elif command == 'level3':
        return {'message': 'Quạt đang chạy ở mức 3'}
    elif command == 'fan_off':
        return {'message': 'Quạt đang tắt'}
    else:
        return {'message': 'Lệnh không đúng'}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))