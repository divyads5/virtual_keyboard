# Virtual Keyboard (Touchless) - Python + OpenCV

This project implements a touchless virtual keyboard using OpenCV and MediaPipe/CVZone for hand tracking and fingertip-based typing.

Features:
- Draws an on-screen keyboard
- Detects fingertip and registers "clicks" when the finger hovers/presses
- Backspace and basic text display

Requirements:
- Python 3.8+
- See `requirements.txt` for needed packages

Quick start (PowerShell):
```powershell
python -m pip install -r "D:/web development/virtual keyboard/requirements.txt"
python "D:/web development/virtual keyboard/virtual_keyboard.py"
```

Notes:
- If `cvzone` hand detector is not available or causes issues, install the exact versions or switch to pure MediaPipe.
- For best results, use a well-lit environment and a webcam that captures the hand clearly.
