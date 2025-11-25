import os
os.environ["TF_USE_LEGACY_KERAS"] = "1"

print("Importing FER...")
from fer.fer import FER
print("FER imported successfully!")

print("Creating FER detector...")
detector = FER(mtcnn=False)
print("FER detector created successfully!")
print("Application should work now.")
