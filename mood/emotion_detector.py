from fer.fer import FER
import cv2

class EmotionDetector:
    def __init__(self):
        # Initialize the FER detector with MTCNN for better accuracy
        # mtcnn=True uses a more accurate CNN-based face detector
        # It's slower but significantly more accurate for emotion detection
        print("Initializing emotion detector with MTCNN...")
        self.detector = FER(mtcnn=True)
        print("Emotion detector ready!")

    def detect_emotion(self, image):
        """
        Detects the dominant emotion in the given image.
        Returns a tuple (emotion, score) or None if no face/emotion found.
        """
        if image is None:
            return None

        try:
            # Get all emotion scores for debugging
            emotions_data = self.detector.detect_emotions(image)
            
            if not emotions_data or len(emotions_data) == 0:
                print("No face detected in the image")
                return None
            
            # Get the first face's emotions
            face_emotions = emotions_data[0]['emotions']
            
            # Print all emotion scores for debugging
            print("\n=== Emotion Scores ===")
            for emotion_name, score in sorted(face_emotions.items(), key=lambda x: x[1], reverse=True):
                print(f"{emotion_name.capitalize()}: {score:.2%}")
            print("=====================\n")
            
            # Get top emotion
            emotion, score = self.detector.top_emotion(image)
            
            print(f">>> Detected: {emotion.upper()} with {score:.2%} confidence <<<\n")
                
            return emotion, score
            
        except Exception as e:
            print(f"Error in emotion detection: {e}")
            return None
