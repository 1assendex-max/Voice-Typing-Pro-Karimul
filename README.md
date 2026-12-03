# KML Voice Typing (Windows 10/11)

বাংলা ও English speech-to-text desktop starter app. It listens in short chunks and pastes recognized text into the currently focused text field (Word, Google Docs in Chrome, Notepad, etc.).

## Features
- Bangla, English, and Auto Detect language modes
- Global hotkey: Ctrl + Alt + Space (start/stop)
- Local Whisper speech recognition; audio is processed on your computer after the model is downloaded
- Automatically pastes recognized text into the currently focused app

## Install from source
1. Install Python 3.10 or 3.11 (64-bit) from python.org.
2. Extract this ZIP.
3. Double-click `install.bat`.
4. Double-click `run.bat`.
5. On first launch, the Whisper `base` model downloads once. Internet is required for this first download.
6. Click the text field in Word/Google Docs/Notepad, then use **Ctrl + Alt + Space** to start listening. Press the hotkey again to stop.

## Build a Windows EXE
After installation, run `build_exe.bat`. The EXE will be created in `dist\KMLVoiceTyping\KMLVoiceTyping.exe`.
The first run still needs internet to download the Whisper model. Later recognition can run offline, provided the model files remain cached.

## Notes
- This is a starter version, not a Microsoft/Google product.
- Recognition speed depends on your CPU. The `base` model balances speed and accuracy; Bangla accuracy may vary with accent, noise, and microphone quality.
- Keep the cursor in the destination document before starting. The app uses Ctrl+V to insert recognized text.
- For best results, speak clearly and pause briefly between phrases.
- If Windows blocks microphone access, enable microphone access in Windows Settings > Privacy & security > Microphone.


## Build EXE using GitHub (no local PyInstaller setup)
1. Create a new GitHub repository.
2. Upload all files and folders from this project, including the hidden `.github/workflows/build-windows.yml` file.
3. Open the repository's **Actions** tab and enable Actions if GitHub asks.
4. Choose **Build KML Voice Typing for Windows** and click **Run workflow** (or push to `main` to start automatically).
5. Wait for the run to finish successfully.
6. Open the completed run and download the **KMLVoiceTyping-Windows** artifact.
7. Extract the downloaded artifact ZIP. Run `KMLVoiceTyping.exe` from the extracted `KMLVoiceTyping` folder.

This workflow creates an onedir build, so keep the EXE together with the other files in that folder. The first launch still downloads the Whisper model; internet is needed for that first model download.
