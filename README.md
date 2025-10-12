# ForeYay-
Audio --> LEDs

## Microcontroller Setup-
Upload ArduinoCode.ino to your arduino and connect your LEDs to the right pins  for led control and serial. Mine is on an attiny85.

# Install Requirments
 > pip install -r requirements.txt 


# Check audio streams
 > python ForeYay.py -l # to see what audio inputs are avalible on your device.

# Run
 > python ForeYay.py -d # to select an audio interface.

# Automation
Edit `litpi.service` and place it in `/etc/systemd/user/`