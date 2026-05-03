# AUDIOS

AUDIOS is an AI-powered sound design generator. It takes an input video, runs computer vision detection to identify objects, poses, and motion, and automatically generates and overlays sound effects onto the video.

## Features
- **Object Detection**: Identifies moving objects in the frame.
- **Pose Detection**: Analyzes human poses and movement.
- **Sound Generation**: Suggests and renders sounds based on visual events.
- **Web Interface**: A sleek, dark-themed React UI to easily upload custom videos or test presets.

## Setup & Local Development

This project uses a Python Flask backend and a React (Vite) frontend.

### Prerequisites
- Python 3.9+
- Node.js 18+
- ffmpeg (must be installed on your system)

### Backend Setup
1. Open a terminal in the root directory.
2. Create and activate a virtual environment (optional but recommended).
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Start the Flask server:
   ```bash
   python app.py
   ```
   The backend will run on `http://localhost:5000`.

### Frontend Setup
1. Open a new terminal and navigate to the `frontend/` directory.
2. Install Node dependencies:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
4. Open the provided localhost URL in your browser to access the AUDIOS app.

## Deployment
This project includes a `render.yaml` file for easy deployment to [Render](https://render.com/). 
Simply connect your GitHub repository to Render as a Blueprint, and it will automatically provision the Flask API Web Service and the React Static Site.
