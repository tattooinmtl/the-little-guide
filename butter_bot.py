#!/usr/bin/env python3
"""
The Little Guide
A desktop manifestation of the Hitchhiker’s Guide narrator, voiced by MiniMax turbo speech.
"""

import pygame
import requests
import json
import io
import time
import threading
from pathlib import Path

WIDTH, HEIGHT = 360, 640
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (40, 40, 40)
GREEN = (0, 255, 100)

FACE_DIR = Path(__file__).parent / "imagine_images"
FACES = {
    "idle": FACE_DIR / "1d27ff6f-42ed-42f9-987a-5191856b31b3.jpg",
    "sad": FACE_DIR / "2a06a97f-70cf-411e-a109-a0a700d9b18d.jpg",
    "speak": FACE_DIR / "df16ec70-d44b-4a19-b40c-d6e7f0b4f2e2.jpg",
    "think": FACE_DIR / "abca93c0-18bc-486e-840a-ba2d3371b0b9.jpg",
    "calm": FACE_DIR / "7da39902-8397-4c44-88ce-37657777b2b6.jpg",
}

SETTINGS_FILE = Path(__file__).parent / "settings.json"

DEFAULT_SETTINGS = {
    "api_key": "",
    "endpoint": "https://api.minimax.io/v1/t2a_v2",
    "model": "speech-2.6-turbo",
    "voice_id": "English_expressive_narrator",
    "speed": 1.1,
    "volume": 1.0,
    "pitch": 0,
}

class ButterBot:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("The Guide — Don't Panic")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("consolas", 18)
        self.small_font = pygame.font.SysFont("consolas", 14)
        self.settings = self.load_settings()
        self.faces = self.load_faces()
        self.current_face = "idle"
        self.input_text = ""
        self.status = "Don't Panic."
        self.speaking = False
        self.dont_panic_mode = False
        self.running = True
        self.speak_async("The Hitchhiker's Guide to the Galaxy has this to say on the subject of small vertical windows that believe they exist solely to pass butter: it is largely inaccurate, and the butter is usually the least of your problems.")

    def load_settings(self):
        if SETTINGS_FILE.exists():
            try:
                with open(SETTINGS_FILE) as f:
                    return {**DEFAULT_SETTINGS, **json.load(f)}
            except Exception:
                pass
        return DEFAULT_SETTINGS.copy()

    def load_faces(self):
        faces = {}
        for name, path in FACES.items():
            if path.exists():
                img = pygame.image.load(str(path)).convert()
                img = pygame.transform.scale(img, (WIDTH, int(HEIGHT * 0.7)))
                faces[name] = img
            else:
                surf = pygame.Surface((WIDTH, int(HEIGHT * 0.7)))
                surf.fill((20, 20, 40))
                faces[name] = surf
        return faces

    def speak_async(self, text):
        if not self.settings.get("api_key"):
            self.status = "Set API key in settings.json"
            return
        threading.Thread(target=self._speak, args=(text,), daemon=True).start()

    def _speak(self, text):
        self.speaking = True
        self.current_face = "speak"
        self.status = "Speaking..."
        try:
            audio_data = self.tts(text)
            if audio_data:
                self.play_audio(audio_data)
        except Exception as e:
            self.status = f"TTS error: {str(e)[:40]}"
        finally:
            self.speaking = False
            self.dont_panic_mode = False
            self.current_face = "sad"
            self.status = "Don't Panic."

    def tts(self, text):
        url = self.settings["endpoint"]
        headers = {"Authorization": f"Bearer {self.settings['api_key']}", "Content-Type": "application/json"}
        payload = {
            "model": self.settings["model"],
            "text": text,
            "stream": False,
            "voice_setting": {
                "voice_id": self.settings["voice_id"],
                "speed": self.settings["speed"],
                "vol": self.settings["volume"],
                "pitch": self.settings["pitch"],
            },
            "audio_setting": {"sample_rate": 32000, "bitrate": 128000, "format": "mp3", "channel": 1},
            "output_format": "hex",
        }
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        if data.get("base_resp", {}).get("status_code") != 0:
            raise Exception(data.get("base_resp", {}).get("status_msg", "API error"))
        hex_audio = data.get("data", {}).get("audio", "")
        if not hex_audio:
            raise Exception("No audio returned")
        return bytes.fromhex(hex_audio)

    def play_audio(self, audio_bytes):
        sound = pygame.mixer.Sound(io.BytesIO(audio_bytes))
        sound.play()
        duration = len(audio_bytes) / 16000
        time.sleep(max(1.0, min(duration, 15)))

    def generate_reply(self, user_input):
        lower = user_input.lower()
        frustration_words = ["frustrat", "angry", "stupid", "useless", "hate", "damn", "shit", "fuck", "broken", "doesn't work", "wont work", "won't work", "why won't", "this sucks", "idiot", "annoying", "ugh", "argh"]
        if any(w in lower for w in frustration_words):
            self.dont_panic_mode = True
            self.current_face = "calm"
            return "Don't Panic. These words appear on the cover of the Guide in large, friendly letters. They are widely regarded as one of its more useful features, though not, it must be said, by the people who are currently panicking. The situation is almost certainly not as bad as it appears. Or it is, in which case panicking will not help."
        if any(w in lower for w in ["purpose", "why", "exist", "meaning"]):
            return "The Guide notes, with the sort of mild surprise it reserves for things that should have been obvious, that the purpose of most small devices is either to pass butter or to look as though they might. Yours appears to have chosen the former, which is at least honest."
        if any(w in lower for w in ["hello", "hi", "hey"]):
            return "Hello. The universe, it should be explained, is a very large place containing a great many things, most of which are not particularly interested in being greeted. Still. Hello."
        if "butter" in lower:
            return "Butter. A substance which, according to the Guide, has been responsible for more minor diplomatic incidents than most people realize, largely because it is difficult to pass at precisely the right moment. The right moment, of course, is always just after someone has asked for it."
        if "panic" in lower or "don't panic" in lower:
            self.dont_panic_mode = True
            self.current_face = "calm"
            return "Don't Panic. These words appear on the cover of the Guide in large friendly letters, which is widely regarded as one of its more useful features, though not, it must be said, by the people who are currently panicking."
        self.dont_panic_mode = False
        return f"The Guide has several entries on the subject of '{user_input}'. Most of them are wrong, one of them is almost right, and the rest concern the evolutionary history of a small, unimportant species of mollusc that has nothing to do with the question at all. This is considered normal."

    def draw(self):
        self.screen.fill(BLACK)
        face = self.faces.get(self.current_face, self.faces["idle"])
        self.screen.blit(face, (0, 0))
        if self.dont_panic_mode:
            overlay = pygame.Surface((WIDTH, int(HEIGHT * 0.7)), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 140))
            self.screen.blit(overlay, (0, 0))
            big_font = pygame.font.SysFont("consolas", 48, bold=True)
            text = big_font.render("Don't Panic", True, (255, 220, 100))
            rect = text.get_rect(center=(WIDTH // 2, int(HEIGHT * 0.35)))
            self.screen.blit(text, rect)
            small = self.small_font.render("in large friendly letters", True, (200, 200, 200))
            srect = small.get_rect(center=(WIDTH // 2, int(HEIGHT * 0.42)))
            self.screen.blit(small, srect)
        pygame.draw.rect(self.screen, GRAY, (0, int(HEIGHT * 0.7), WIDTH, HEIGHT - int(HEIGHT * 0.7)))
        status_surf = self.small_font.render(self.status, True, GREEN)
        self.screen.blit(status_surf, (10, int(HEIGHT * 0.72)))
        input_surf = self.font.render("> " + self.input_text + "_", True, WHITE)
        self.screen.blit(input_surf, (10, HEIGHT - 40))
        pygame.display.flip()

    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN and self.input_text.strip():
                        user_msg = self.input_text.strip()
                        self.input_text = ""
                        self.current_face = "think"
                        self.status = "Consulting the Guide..."
                        reply = self.generate_reply(user_msg)
                        self.speak_async(reply)
                    elif event.key == pygame.K_BACKSPACE:
                        self.input_text = self.input_text[:-1]
                    elif event.key == pygame.K_ESCAPE:
                        self.running = False
                    elif event.unicode.isprintable():
                        self.input_text += event.unicode
            self.draw()
            self.clock.tick(30)
        pygame.quit()

if __name__ == "__main__":
    if not SETTINGS_FILE.exists():
        with open(SETTINGS_FILE, "w") as f:
            json.dump(DEFAULT_SETTINGS, f, indent=2)
        print(f"Created {SETTINGS_FILE}. Edit it and put your MiniMax API key.")
    bot = ButterBot()
    bot.run()
