# sounds.py
import math
import random
from array import array
import pygame


class SoundManager:
    def __init__(self):
        self.enabled = False
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)
            self.enabled = True
        except pygame.error:
            return

        # Klasyczny 4-nutowy marsz Space Invaders
        self.march_notes = [
            self._make_square(98, 0.08, 0.20),
            self._make_square(87, 0.08, 0.20),
            self._make_square(82, 0.08, 0.20),
            self._make_square(73, 0.08, 0.20),
        ]
        self.march_idx = 0

        self.shoot = self._make_sweep(1150, 260, 0.11, 0.20, square=True)
        self.invader_hit = self._make_sweep(420, 110, 0.14, 0.24, square=True)
        self.player_hit = self._make_noise(0.45, 0.32)
        self.ufo_ping = self._make_sweep(580, 820, 0.14, 0.16, square=False)
        self.ufo_hit = self._make_sweep(980, 180, 0.35, 0.28, square=True)
        self.wave_clear = self._make_fanfare([523, 659, 784, 1046], 0.09, 0.24)
        self.extra_life = self._make_fanfare([659, 784, 1318, 1046, 1175, 1568], 0.07, 0.22)
        self.game_over = self._make_fanfare([392, 349, 330, 262], 0.16, 0.26)

    def _make_square(self, freq, duration, volume):
        sample_rate = 44100
        n_samples = int(sample_rate * duration)
        buf = array("h")
        phase = 0.0
        for i in range(n_samples):
            t = i / n_samples
            phase += 2.0 * math.pi * freq / sample_rate
            fade = 1.0 - (t * 0.7)
            raw = 1.0 if math.sin(phase) >= 0 else -1.0
            buf.append(int(raw * 32767 * volume * fade))
        return pygame.mixer.Sound(buffer=buf)

    def _make_sweep(self, start_freq, end_freq, duration, volume, square=False):
        sample_rate = 44100
        n_samples = int(sample_rate * duration)
        buf = array("h")
        phase = 0.0
        for i in range(n_samples):
            t = i / n_samples
            freq = start_freq + (end_freq - start_freq) * t
            phase += 2.0 * math.pi * freq / sample_rate
            fade = 1.0 - t
            wave = (1.0 if math.sin(phase) >= 0 else -1.0) if square else math.sin(phase)
            buf.append(int(wave * 32767 * volume * fade))
        return pygame.mixer.Sound(buffer=buf)

    def _make_noise(self, duration, volume):
        sample_rate = 44100
        n_samples = int(sample_rate * duration)
        buf = array("h")
        for i in range(n_samples):
            fade = (1.0 - (i / n_samples)) ** 1.4
            buf.append(int(random.uniform(-1, 1) * 32767 * volume * fade))
        return pygame.mixer.Sound(buffer=buf)

    def _make_fanfare(self, freqs, note_dur, volume):
        sample_rate = 44100
        buf = array("h")
        phase = 0.0
        for freq in freqs:
            n_samples = int(sample_rate * note_dur)
            for i in range(n_samples):
                fade = 1.0 - (i / n_samples) * 0.45
                phase += 2.0 * math.pi * freq / sample_rate
                wave = 1.0 if math.sin(phase) >= 0 else -1.0
                buf.append(int(wave * 32767 * volume * fade))
        return pygame.mixer.Sound(buffer=buf)

    def _play(self, sound):
        if self.enabled and sound is not None:
            sound.play()

    def play_march(self):
        if not self.enabled:
            return
        self.march_notes[self.march_idx].play()
        self.march_idx = (self.march_idx + 1) % len(self.march_notes)

    def play_shoot(self):
        self._play(self.shoot)

    def play_invader_hit(self):
        self._play(self.invader_hit)

    def play_player_hit(self):
        self._play(self.player_hit)

    def play_ufo_ping(self):
        self._play(self.ufo_ping)

    def play_ufo_hit(self):
        self._play(self.ufo_hit)

    def play_wave_clear(self):
        self._play(self.wave_clear)

    def play_extra_life(self):
        self._play(self.extra_life)

    def play_game_over(self):
        self._play(self.game_over)
