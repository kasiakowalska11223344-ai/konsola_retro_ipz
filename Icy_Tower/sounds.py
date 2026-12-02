import pygame
import math
import random
from array import array


class SoundManager:
    def __init__(self):
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)

        self.jump = self._make_sweep(260, 580, 0.12, 0.25)
        self.super_jump = self._make_sweep(300, 950, 0.24, 0.32)
        self.wall_bounce = self._make_sweep(200, 110, 0.08, 0.30)
        self.crack = self._make_noise(0.18, 0.35)
        self.combo_step = self._make_sweep(520, 780, 0.10, 0.25)
        self.combo_end = self._make_fanfare([523, 659, 784, 1046], 0.08, 0.30)
        self.hurry = self._make_fanfare([440, 880, 440, 880], 0.09, 0.30)
        self.game_over = self._make_sweep(420, 95, 0.45, 0.35)

    def _make_sweep(self, start_freq, end_freq, duration, volume):
        sample_rate = 44100
        n_samples = int(sample_rate * duration)
        buf = array('h')
        phase = 0.0
        for i in range(n_samples):
            t = i / n_samples
            freq = start_freq + (end_freq - start_freq) * t
            phase += 2.0 * math.pi * freq / sample_rate
            fade = 1.0 - t
            val = int(math.sin(phase) * 32767 * volume * fade)
            buf.append(val)
        return pygame.mixer.Sound(buffer=buf)

    def _make_noise(self, duration, volume):
        sample_rate = 44100
        n_samples = int(sample_rate * duration)
        buf = array('h')
        for i in range(n_samples):
            fade = (1.0 - (i / n_samples)) ** 1.6
            val = int(random.uniform(-1, 1) * 32767 * volume * fade)
            buf.append(val)
        return pygame.mixer.Sound(buffer=buf)

    def _make_fanfare(self, freqs, note_dur, volume):
        sample_rate = 44100
        buf = array('h')
        phase = 0.0
        for freq in freqs:
            n_samples = int(sample_rate * note_dur)
            for i in range(n_samples):
                fade = 1.0 - (i / n_samples) * 0.5
                phase += 2.0 * math.pi * freq / sample_rate
                val = int(math.sin(phase) * 32767 * volume * fade)
                buf.append(val)
        return pygame.mixer.Sound(buffer=buf)


sfx = SoundManager()