import os
os.environ["TF_USE_LEGACY_KERAS"] = "1"

from flask import Flask, render_template, Response, jsonify, request, redirect, url_for, flash, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from camera import VideoCamera
from emotion_detector import EmotionDetector
from music_recommender import MusicRecommender
from models import db, User
from forms import LoginForm, RegistrationForm
import cv2

app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'

# Initialize modules (lazy loading for camera to avoid webcam access at import)
camera = None
emotion_detector = EmotionDetector()
music_recommender = MusicRecommender()

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def get_camera():
    global camera
    if camera is None:
        try:
            camera = VideoCamera()
        except RuntimeError as e:
            # Log the error and re-raise with user-friendly message
            print(f"Camera initialization failed: {e}")
            raise RuntimeError(
                "Unable to access webcam. Please check your camera connection and permissions."
            ) from e
    return camera

# Authentication routes
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter(
            (User.username == form.username.data) | (User.email == form.username.data)
        ).first()
        
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember_me.data)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('home'))
        else:
            flash('Invalid username/email or password', 'error')
    
    return render_template('login.html', form=form)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
    
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('signup.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

# Main application routes
@app.route('/')
@login_required
def home():
    return render_template('home.html')

@app.route('/detect')
@login_required
def detect():
    return render_template('detect.html')

@app.route('/recommendations')
@login_required
def recommendations():
    emotion = session.get('emotion')
    videos = session.get('videos', [])
    return render_template('recommendations.html', emotion=emotion, videos=videos)

@app.route('/profile')
@login_required
def profile():
    return render_template('profile.html')

@app.route('/update_language', methods=['POST'])
@login_required
def update_language():
    language = request.form.get('language', 'english')
    session['language'] = language
    
    # Check if it's an AJAX request
    if request.headers.get('Content-Type') == 'application/x-www-form-urlencoded':
        return jsonify({'success': True, 'language': language})
    
    # Otherwise, redirect with flash message (for form submissions)
    flash(f'Language preference updated to {language.title()}', 'success')
    return redirect(url_for('profile'))

# API routes
@app.route('/video_feed')
@login_required
def video_feed():
    return Response(gen(get_camera()),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

def gen(camera):
    while True:
        frame = camera.get_frame()
        if frame:
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n\r\n')

@app.route('/api/detect_emotion')
@login_required
def api_detect_emotion():
    print("\n" + "="*50)
    print("🎯 DETECT EMOTION API CALLED!")
    print("="*50)
    
    # Get language from session or default to english
    language = session.get('language', 'english')
    print(f"Language from session: {language}")
    
    print("\n" + "="*50)
    print("Starting multi-frame emotion detection...")
    print("="*50)
    
    # Multi-frame detection: sample 5 frames and pick the best result
    detections = []
    camera_obj = get_camera()
    
    for i in range(5):
        raw_frame = camera_obj.get_raw_frame()
        if raw_frame is None:
            print(f"Frame {i+1}/5: Could not capture")
            continue
        
        # Detect emotion in this frame
        result = emotion_detector.detect_emotion(raw_frame)
        
        if result:
            emotion, score = result
            detections.append({'emotion': emotion, 'score': score})
            print(f"Frame {i+1}/5: {emotion} ({score:.2%})")
        else:
            print(f"Frame {i+1}/5: No face detected")
    
    # If we have any successful detections, pick the one with highest confidence
    if detections:
        best_detection = max(detections, key=lambda x: x['score'])
        emotion = best_detection['emotion']
        score = best_detection['score']
        
        print(f"\n>>> FINAL RESULT: {emotion.upper()} with {score:.2%} confidence <<<")
        print("="*50 + "\n")
        
        # Get music recommendations with language
        videos = music_recommender.get_recommendations(emotion, language)
        
        # Store in session
        session['emotion'] = emotion
        session['videos'] = videos
        session['confidence'] = float(score)
        
        return jsonify({
            'emotion': emotion,
            'confidence': float(score),
            'success': True
        })
    else:
        # No face detected in any frame
        print("\n>>> FINAL RESULT: No face detected in any frame <<<")
        print("="*50 + "\n")
        
        return jsonify({
            'error': 'No face detected',
            'message': 'Please ensure your face is clearly visible to the camera',
            'success': False
        }), 400

if __name__ == '__main__':
    # Create database tables
    with app.app_context():
        db.create_all()
    
    from waitress import serve
    print("Starting server on http://localhost:5000")
    print("Press Ctrl+C to stop")
    serve(app, host='0.0.0.0', port=5000)
