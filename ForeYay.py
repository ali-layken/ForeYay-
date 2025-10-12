import argparse, time
import numpy as np
import sounddevice as sd
import librosa as rosa
import collections
from collections import deque
import serial

def IntOrStr(text):
    try:
        return int(text)
    except ValueError:
        return text

bands = {
    'low':  (20, 250),     # bass
    'mid':  (250, 4000),   # mids
    'high': (4000, 16000)  # highs
}
history_len = 512
band_hist = {name: deque(maxlen=history_len) for name in bands}

# Silence consts
SILENCE_THRESHOLD = 1e-3
SILENCE_TIMEOUT = 4
last_active = time.time()
prev_rgb = np.array([0.0, 0.0, 0.0])

def scale_led(val, max_recent):
    if max_recent <= 0:
        return 0
    norm = min(val / max_recent, 1.0)
    return int(norm * 255)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('-l', '--list-devices', action='store_true', help='\nlist audio devices')
    parser.add_argument('-p', '--port', type=str, default='/dev/ttyUSB0', help='serial port (e.g. /dev/ttyUSB0)')
    parser.add_argument('-d', '--device', type=IntOrStr, help='input device (numeric ID or substring)')
    
    args = parser.parse_args()
    ser = serial.Serial(args.port, 9600)
    samplerate = sd.query_devices(args.device, 'input')['default_samplerate']

    def callback(indata, frames, time_info, status):
        global last_active, prev_rgb
        if status: print("Audio warning:", status, flush=True)
        if frames == 0: return
        
        rms = float(np.sqrt(np.mean(indata[:, 0] ** 2)))

        # Silence check
        if rms < SILENCE_THRESHOLD:
            if time.time() - last_active > SILENCE_TIMEOUT:
                prev_rgb *= 0.9
                ser.write(prev_rgb)
            return
        last_active = time.time()
        
        
        magnitude = np.abs(np.fft.rfft(indata[:, 0]))
        N = len(indata[:,0])
        freqs = np.fft.rfftfreq(N, 1/samplerate)
        freqs[0] = 1e-6
        
        # Compute A-weighting for each frequency bin (in dB)
        A_weights = rosa.A_weighting(freqs)
        # Convert dB weights to linear scale **power** multipliers
        power_weights = 10 ** (A_weights / 10.0)

        # Apply weighting to the power spectrum
        power_spectrum = magnitude**2
        perceptual_power = power_spectrum * power_weights

        # Calculate average perceptual power in each band
        band_power = {}
        for name, (f_low, f_high) in bands.items():
            idx = np.where((freqs >= f_low) & (freqs < f_high))[0]
            band_power[name] = float(np.mean(perceptual_power[idx]))
            band_hist[name].append(band_power[name])
        # print(band_power)
        
        led_vals = {}
        for name in bands.keys():
            recent_max = max(band_hist[name]) if band_hist[name] else 1.0
            led_vals[name] = scale_led(band_power[name], recent_max)

        # Map bands → LED channels (example: low→R, mid→G, high→B)
        r = led_vals['low']
        g = led_vals['mid']
        b = led_vals['high']

        # Ensure minimum combined brightness (sum ≥225)
        total = r + g + b
        if total < 225:
            scale = 225 / max(total, 1)
            r = min(int(r * scale), 255)
            g = min(int(g * scale), 255)
            b = min(int(b * scale), 255)
        prev_rgb = np.array([g, b, r], dtype=float)
        
        ser.write(bytes([int(x) for x in prev_rgb]))
        
    try:
        with sd.InputStream(device = args.device, channels = 1, callback = callback, blocksize = int(samplerate * 50 / 1000), samplerate = samplerate):
            while True:
                response = input()
                if response in ('', 'q', 'Q'):
                    break
    except KeyboardInterrupt:
        parser.exit('Interrupted by user')
    except Exception as e:
        parser.exit(type(e).__name__ + ': ' + str(e))
    finally:
        ser.close()
        print("Serial closed.")
    
if __name__ == "__main__":
    main()
