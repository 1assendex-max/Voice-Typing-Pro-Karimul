@echo off
call .venv\Scripts\activate
pyinstaller --noconfirm --clean --windowed --name KMLVoiceTyping app.py
pause
