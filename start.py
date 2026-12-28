
import subprocess
import webbrowser
import time
import os
import sys

# Folderul aplicației
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Python din mediul virtual
PYTHON = sys.executable

# Fișierul Flask
APP = os.path.join(BASE_DIR, "terminal.py")

print("Starting PyTerminal...")

# Pornește serverul
server = subprocess.Popen(
    [PYTHON, APP],
    cwd=BASE_DIR
)

# Așteaptă pornirea serverului
time.sleep(2)

# Deschide browserul
webbrowser.open("http://127.0.0.1:5000")

print("PyTerminal started successfully!")
print("Press CTRL+C to stop.")

try:
    server.wait()
except KeyboardInterrupt:
    print("Stopping PyTerminal...")
    server.terminate()
    server.wait()
