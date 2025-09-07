import argparse
import math
import numpy as np
import shutil
import pygame
import sounddevice as sd
from datetime import datetime

startTime = datetime.now()
usage_line = ' press <enter> to quit, +<enter> or -<enter> to change scaling '


def IntOrStr(text):
    try:
        return int(text)
    except ValueError:
        return text

try:
    columns, _ = shutil.get_terminal_size()
except AttributeError:
    columns = 80

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('-l', '--list-devices', action='store_true',
                    help='\nlist audio devices')
    parser.add_argument('-d', '--device', type=IntOrStr,
                    help='input device (numeric ID or substring)')
    
    args = parser.parse_args()
    samplerate = sd.query_devices(args.device, 'input')['default_samplerate']
    
    print (sd.query_devices(args.device, 'input')['max_input_channels'])

    high = 17000
    low  = 0
    delta_f = (high - low) / (columns - 1)
    fftsize = math.ceil(samplerate / delta_f)
    low_bin = math.floor(low / delta_f)

    def callback(indata, frames, time, status):
        if status:
            text = ' ' + str(status) + ' '
            print('\x1b[34;40m', text.center(80, '#'),
                  '\x1b[0m', sep='')
        if any(indata):
            magnitude = np.abs(np.fft.rfft(indata[:, 0], n=fftsize))
            magnitude *= 10 / fftsize
            #print(f"indata: {type(indata)}\nframes: {type(frames)}\ntime: {type(time)}\nstatus: {type(status)}\nmagnitude: {type(magnitude)}")
            print(f"indata: {indata.shape}\nframes: - {frames}\ntime: {time}\nstatus: {status}\nmagnitude: {magnitude.shape}")
        else:
            print('no input')

        
    try:
        with sd.InputStream(device=args.device, channels=1, callback=callback, blocksize=int(samplerate * 50 / 1000), samplerate=samplerate):
            while True:
                response = input()
                if response in ('', 'q', 'Q'):
                    break
                for ch in response:
                    if ch == '+':
                        args.gain *= 2
                    elif ch == '-':
                        args.gain /= 2
                    else:
                        print('\x1b[31;40m', usage_line.center(columns, '#'),
                              '\x1b[0m', sep='')
                        break
    
    except KeyboardInterrupt:
        parser.exit('Interrupted by user')
    except Exception as e:
        parser.exit(type(e).__name__ + ': ' + str(e))


    
if __name__ == "__main__":
    main()
    print(datetime.now()-startTime)
