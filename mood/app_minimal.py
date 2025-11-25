import os
os.environ["TF_USE_LEGACY_KERAS"] = "1"

from flask import Flask, jsonify
from camera import VideoCamera
from emotion_detector import EmotionDetector
from music_recommender import MusicRecommender

app = Flask(__name__)

# Initialize modules (lazy loading for camera)
camera = None
emotion_detector = EmotionDetector()
music_recommender = MusicRecommender()

def get_camera():
    global camera
    if camera is None:
        camera = VideoCamera()
    return camera

@app.route('/')
def index():
    return '''
    <!DOCTYPE html>
    <html>
    <head><title>Mood Music</title></head>
    <body>
        <h1>Mood Music Recommender</h1>
        <img src="/video_feed" width="640" height="480">
        <button onclick="getRecommendation()">Get Recommendations</button>
        <div id="results"></div>
        <script>
        async function getRecommendation() {
            const response = await fetch('/get_recommendation');
            const data = await response.json();
            document.getElementById('results').innerHTML = 
                '<h2>Emotion: ' + data.emotion + '</h2>' +
                '<p>Videos: ' + JSON.stringify(data.videos) + '</p>';
        }
        </script>
    </body>
    </html>
    '''

def gen(camera):
    while True:
        frame = camera.get_frame()
        if frame:
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n\r\n')

from flask import Response

@app.route('/video_feed')
def video_feed():
    return Response(gen(get_camera()),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/get_recommendation')
def get_recommendation():
    raw_frame = get_camera().get_raw_frame()
    if raw_frame is None:
        return jsonify({'error': 'Could not capture frame'}), 500

    result = emotion_detector.detect_emotion(raw_frame)
    
    if result:
        emotion, score = result
        videos = music_recommender.get_recommendations(emotion)
        return jsonify({
            'emotion': emotion,
            'confidence': float(score),
            'videos': videos
        })
    else:
        return jsonify({
            'emotion': 'neutral',
            'confidence': 0.0,
            'videos': music_recommender.get_recommendations('neutral'),
            'message': 'No face detected'
        })

if __name__ == '__main__':
    print("Starting Flask server on http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=False)
