import os
import wave, struct, math

os.makedirs('sounds', exist_ok=True)

def create_beep(filename, freq=440.0, duration=0.1, sample_rate=44100):
    if os.path.exists(filename):
        return
    with wave.open(filename, 'w') as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sample_rate)
        for i in range(int(duration * sample_rate)):
            value = int(10000.0 * math.sin(2.0 * math.pi * freq * i / sample_rate))
            f.writeframesraw(struct.pack('<h', value))

create_beep('sounds/eat.wav', freq=880.0, duration=0.1)
create_beep('sounds/die.wav', freq=150.0, duration=0.4)
