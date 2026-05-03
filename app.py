import os
import uuid
import traceback
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename

# Import the existing pipeline
from main import run_detection_pipeline

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})  # Enable CORS for the React frontend

# Configure upload and output directories
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
OUTPUT_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'outputs')
PRESET_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'videos')

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

@app.route('/', methods=['GET'])
def index():
    return "AUDIOS API is running"

@app.route('/presets', methods=['GET'])
def get_presets():
    try:
        if not os.path.exists(PRESET_FOLDER):
            return jsonify({'presets': []})
        videos = [f for f in os.listdir(PRESET_FOLDER) if os.path.isfile(os.path.join(PRESET_FOLDER, f)) and f.lower().endswith(('.mp4', '.mov', '.avi', '.mkv'))]
        return jsonify({'presets': videos})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/process', methods=['POST', 'OPTIONS'])
def process_video():
    if request.method == 'OPTIONS':
        return '', 204
        
    try:
        input_path = None
        
        # Check if a preset video was selected
        if 'preset' in request.form and request.form['preset']:
            preset_name = request.form['preset']
            preset_path = os.path.join(PRESET_FOLDER, preset_name)
            if not os.path.exists(preset_path):
                return jsonify({'error': f'Preset video not found: {preset_name}'}), 404
            input_path = preset_path
            
        # Or check if a file was uploaded
        elif 'video' in request.files:
            file = request.files['video']
            if file.filename == '':
                return jsonify({'error': 'No selected file'}), 400
                
            filename = secure_filename(file.filename)
            unique_filename = f"{uuid.uuid4().hex}_{filename}"
            input_path = os.path.join(UPLOAD_FOLDER, unique_filename)
            file.save(input_path)
            
        else:
            return jsonify({'error': 'No video file or preset provided'}), 400

        # Generate a unique output path
        output_filename = f"output_{uuid.uuid4().hex}.mp4"
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)

        # Run the detection pipeline
        print(f"Running pipeline on: {input_path}")
        run_detection_pipeline(input_path, output_video=output_path)

        # Check if the output file was created successfully
        if not os.path.exists(output_path):
            return jsonify({'error': 'Pipeline failed to generate output video'}), 500

        # Return the processed video file
        response = send_file(output_path, mimetype='video/mp4', as_attachment=True, download_name='audios_output.mp4')
        response.headers['Access-Control-Allow-Origin'] = '*'
        return response

    except Exception as e:
        error_message = str(e)
        print("ERROR processing video:")
        print(traceback.format_exc())
        response = jsonify({
            'error': 'An error occurred during video processing',
            'details': error_message
        })
        response.status_code = 500
        response.headers['Access-Control-Allow-Origin'] = '*'
        return response

if __name__ == '__main__':
    # Use 0.0.0.0 for deployment, 5000 is standard Flask port
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=False)
