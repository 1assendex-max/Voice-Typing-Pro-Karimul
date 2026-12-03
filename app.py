import sys
import threading
import queue
import time
import tkinter as tk
from tkinter import ttk, messagebox

import numpy as np
import sounddevice as sd
import keyboard
import pyperclip
from faster_whisper import WhisperModel

APP_NAME = "KML Voice Typing"
SAMPLE_RATE = 16000
CHUNK_SECONDS = 5
MODEL_SIZE = "base"  # Multilingual Whisper model; downloaded once on first launch.

class VoiceTypingApp:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("360x300")
        self.root.resizable(False, False)
        self.root.attributes("-topmost", True)

        self.model = None
        self.recording = False
        self.worker = None
        self.audio_queue = queue.Queue()
        self.stop_event = threading.Event()
        self.stream = None
        self.status = tk.StringVar(value="প্রস্তুত • Ready")
        self.language = tk.StringVar(value="বাংলা (Bangla)")
        self.auto_paste = tk.BooleanVar(value=True)

        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass

        outer = ttk.Frame(root, padding=16)
        outer.pack(fill="both", expand=True)

        ttk.Label(outer, text="KML Voice Typing", font=("Segoe UI", 17, "bold")).pack(pady=(0, 3))
        ttk.Label(outer, text="বাংলা ও English ভয়েস থেকে সরাসরি টাইপ", font=("Segoe UI", 9)).pack()

        self.mic_button = tk.Button(
            outer, text="🎙  START LISTENING", font=("Segoe UI", 12, "bold"),
            bg="#ccecff", fg="#073b59", activebackground="#a9ddf7",
            relief="flat", height=2, command=self.toggle_recording
        )
        self.mic_button.pack(fill="x", pady=14)

        ttk.Label(outer, text="ভাষা / Language").pack(anchor="w")
        self.language_box = ttk.Combobox(
            outer, textvariable=self.language, state="readonly",
            values=["বাংলা (Bangla)", "English", "Auto Detect"]
        )
        self.language_box.pack(fill="x", pady=(3, 8))

        ttk.Checkbutton(
            outer, text="Recognized text automatically type/paste",
            variable=self.auto_paste
        ).pack(anchor="w")

        ttk.Label(outer, textvariable=self.status, foreground="#176b45",
                  wraplength=320).pack(pady=(12, 3))
        ttk.Label(
            outer, text="Hotkey: Ctrl + Alt + Space  |  Stop: press again",
            font=("Segoe UI", 8), foreground="#666"
        ).pack()

        self.root.protocol("WM_DELETE_WINDOW", self.close)
        keyboard.add_hotkey("ctrl+alt+space", self.toggle_recording)
        self.root.after(250, self.check_queue)
        self.root.after(500, self.load_model)

    def set_status(self, value):
        self.root.after(0, lambda: self.status.set(value))

    def load_model(self):
        self.status.set("Speech model loading… প্রথমবার ইন্টারনেট লাগবে")
        threading.Thread(target=self._load_model_worker, daemon=True).start()

    def _load_model_worker(self):
        try:
            self.model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")
            self.set_status("প্রস্তুত • Ready (মডেল লোড হয়েছে)")
        except Exception as e:
            self.set_status("মডেল লোড হয়নি। ইন্টারনেট/ইনস্টলেশন পরীক্ষা করুন।")
            self.root.after(0, lambda: messagebox.showerror("Model error", str(e)))

    def toggle_recording(self):
        if self.model is None:
            self.set_status("Speech model এখনও প্রস্তুত নয়…")
            return
        if not self.recording:
            self.start_recording()
        else:
            self.stop_recording()

    def start_recording(self):
        self.recording = True
        self.stop_event.clear()
        self.mic_button.config(text="■  STOP LISTENING", bg="#ffd6d6", fg="#7a1111")
        self.set_status("শুনছি… Speak now / এখন কথা বলুন")
        self.worker = threading.Thread(target=self.record_loop, daemon=True)
        self.worker.start()

    def stop_recording(self):
        self.recording = False
        self.stop_event.set()
        self.mic_button.config(text="🎙  START LISTENING", bg="#ccecff", fg="#073b59")
        self.set_status("বন্ধ হচ্ছে…")

    def record_loop(self):
        try:
            while not self.stop_event.is_set():
                audio = sd.rec(
                    int(CHUNK_SECONDS * SAMPLE_RATE),
                    samplerate=SAMPLE_RATE, channels=1, dtype="float32"
                )
                # Capture in short blocks so Stop responds promptly.
                remaining = int(CHUNK_SECONDS * 10)
                while remaining > 0 and not self.stop_event.is_set():
                    sd.sleep(100)
                    remaining -= 1
                sd.stop()
                if self.stop_event.is_set():
                    break
                samples = np.asarray(audio).reshape(-1)
                if samples.size:
                    self.audio_queue.put(samples.copy())
        except Exception as e:
            self.set_status("মাইক্রোফোন সমস্যা: " + str(e))
            self.root.after(0, self.reset_button)

    def reset_button(self):
        self.recording = False
        self.mic_button.config(text="🎙  START LISTENING", bg="#ccecff", fg="#073b59")

    def check_queue(self):
        try:
            while True:
                samples = self.audio_queue.get_nowait()
                threading.Thread(target=self.transcribe, args=(samples,), daemon=True).start()
        except queue.Empty:
            pass
        self.root.after(250, self.check_queue)

    def transcribe(self, samples):
        try:
            lang_choice = self.language.get()
            lang = {"বাংলা (Bangla)": "bn", "English": "en", "Auto Detect": None}.get(lang_choice)
            segments, info = self.model.transcribe(
                samples, language=lang, beam_size=1, vad_filter=True
            )
            text = "".join(seg.text for seg in segments).strip()
            if text:
                self.set_status("লিখিত হচ্ছে: " + text[:100])
                if self.auto_paste.get():
                    pyperclip.copy(text + " ")
                    keyboard.press_and_release("ctrl+v")
            else:
                self.set_status("কথা শনাক্ত হয়নি • আবার বলুন")
        except Exception as e:
            self.set_status("Transcription error: " + str(e))

    def close(self):
        self.stop_event.set()
        try:
            keyboard.remove_hotkey("ctrl+alt+space")
        except Exception:
            pass
        try:
            sd.stop()
        except Exception:
            pass
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = VoiceTypingApp(root)
    root.mainloop()