import os
os.environ["TF_USE_LEGACY_KERAS"] = "1"

print("Testing imports one by one...")

print("1. Importing Flask modules...")
from flask import Flask, render_template, Response, jsonify
print("   ✓ Flask imports OK")

print("2. Importing camera...")
from camera import VideoCamera
print("   ✓ camera.py OK")

print("3. Importing emotion_detector...")
from emotion_detector import EmotionDetector
print("   ✓ emotion_detector.py OK")

print("4. Importing music_recommender...")
from music_recommender import MusicRecommender
print("   ✓ music_recommender.py OK")

print("5. Importing cv2...")
import cv2
print("   ✓ cv2 OK")

print("\nAll imports successful! The app should work.")
