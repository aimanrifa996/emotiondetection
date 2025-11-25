import os
os.environ["TF_USE_LEGACY_KERAS"] = "1"

from flask import Flask

print("Creating Flask app...")
app = Flask(__name__)

print("Flask app created successfully!")
print("Testing if app can run...")

if __name__ == '__main__':
    print("Starting Flask server...")
    app.run(host='0.0.0.0', port=5000, debug=True)
