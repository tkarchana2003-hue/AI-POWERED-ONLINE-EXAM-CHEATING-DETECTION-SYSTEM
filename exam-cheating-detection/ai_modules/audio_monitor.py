import numpy as np
from collections import deque

try:
    import sounddevice as sd
    SOUNDDEVICE_AVAILABLE = True
except ImportError:
    SOUNDDEVICE_AVAILABLE = False


class AudioMonitorModule:
    def __init__(self, sample_rate=16000, buffer_seconds=2):
        self.sample_rate = sample_rate
        self.buffer_seconds = buffer_seconds
        self.audio_buffer = deque(maxlen=sample_rate * buffer_seconds)
        self.is_recording = False
        self.stream = None

    def _audio_callback(self, in_data, frames, time_info, status):
        audio_data = in_data.copy()
        self.audio_buffer.extend(audio_data.tolist())

    def start_recording(self):
        if self.is_recording or not SOUNDDEVICE_AVAILABLE:
            return False
        try:
            self.stream = sd.InputStream(
                samplerate=self.sample_rate,
                channels=1,
                dtype='float32',
                callback=self._audio_callback,
                blocksize=1024
            )
            self.stream.start()
            self.is_recording = True
            return True
        except Exception:
            return False

    def stop_recording(self):
        if self.stream is not None:
            self.stream.stop()
            self.stream.close()
            self.stream = None
        self.is_recording = False

    def get_energy_level(self):
        if len(self.audio_buffer) < self.sample_rate // 10:
            return 0.0
        audio_array = np.array(list(self.audio_buffer)[-self.sample_rate // 2:])
        rms = np.sqrt(np.mean(audio_array ** 2))
        return float(rms)

    def detect_voice(self):
        energy = self.get_energy_level()
        return energy > 0.05, energy

    def analyze(self, frame=None):
        results = {
            'noise_detected': False,
            'voice_detected': False,
            'energy_level': 0.0,
            'alert': None
        }

        if not self.is_recording:
            started = self.start_recording()
            if not started:
                return results

        voice_detected, energy = self.detect_voice()
        results['energy_level'] = energy
        results['voice_detected'] = voice_detected

        if voice_detected:
            results['noise_detected'] = True
            results['alert'] = 'VOICE_DETECTED'

        return results

    def __del__(self):
        self.stop_recording()
