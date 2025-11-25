import sys
import traceback

try:
    print("Attempting to import FER...")
    from fer import FER
    print("FER imported successfully.")
except Exception:
    print("FER import failed.")
    with open("debug_error.txt", "w") as f:
        traceback.print_exc(file=f)
