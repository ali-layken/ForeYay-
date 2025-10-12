#include <SoftwareSerial.h>

// Value Definitions
//////// Constants
const float gammaVal = 2.2;  // perceptual correction
const unsigned long RX_TIMEOUT = 10000;
unsigned long lastRxTime = 0;
//////// Pins
const int ledPins[3] = {4, 0, 1};  // {Red, Green, Blue}
const int RX_PIN = 2; 
const int TX_PIN = 3;

// C++ definitions
struct Color {
  int r, g, b;
};
SoftwareSerial usbSerial(RX_PIN, TX_PIN);
// // Named colors
const Color RED     = {255,   0,   0};
const Color YELLOW  = {255, 255,   0};
const Color GREEN   = {  0, 255,   0};
const Color CYAN    = {  0, 255, 255};
const Color BLUE    = {  0,   0, 255};
const Color MAGENTA = {255,   0, 255};
const Color WHITE   = {255, 255, 255};

// Helpers
int gammaCorrect(int val) {
  float norm = val / 255.0;
  float corrected = pow(norm, gammaVal);
  return (int)(corrected * 255.0 + 0.5);
}

//////// helper to set 3 PWM values with gamma correction
void setColor(int r, int g, int b) {
  analogWrite(ledPins[0], gammaCorrect(r));
  analogWrite(ledPins[1], gammaCorrect(g));
  analogWrite(ledPins[2], gammaCorrect(b));
}

//////// crossfade from one color to another
void fadeTo(Color c1, Color c2, int steps) {
  unsigned long lastStepTime = millis();
  
  for (int i = 0; i <= steps; i++) {
    if (usbSerial.available()) return;
    
    // Wait until it's time for the next step
    while (millis() - lastStepTime < 10) {
      if (usbSerial.available()) return;  // check again while waiting
    }
    lastStepTime = millis();

    float t = i / (float)steps;
    float tt = t * t * (3 - 2 * t);
    int r = (int)(c1.r + (c2.r - c1.r) * tt);
    int g = (int)(c1.g + (c2.g - c1.g) * tt);
    int b = (int)(c1.b + (c2.b - c1.b) * tt);

     // Ensure sum ≥ 255
    if (r + g + b < 255) {
      int deficit = 255 - (r + g + b);
      if (r > g && r > b) r += deficit;
      else if (g > r && g > b) g += deficit;
      else b += deficit;
    }

    setColor(r, g, b);
  }
}


// Attytiny API functions
void setup() {
  for (int i = 0; i < 3; i++) {
    pinMode(ledPins[i], OUTPUT);
  }
  usbSerial.begin(9600);
}

void loop() {
    static int buf[3];
    static int idx = 0;
    
    if (usbSerial.available()) {
      buf[idx] = usbSerial.read();
      if (idx == 2) {
        setColor(buf[0], buf[1], buf[2]);
        lastRxTime = millis();
      } 
      idx = (idx + 1) % 3;
    } else if (millis() - lastRxTime > RX_TIMEOUT) {
      idx = 0;
      usbSerial.println("Entering Fade Loop...");
      fadeTo(RED,     YELLOW,  300); // Red to Yellow
      fadeTo(YELLOW,  GREEN,   300); // Yellow to Green
      fadeTo(GREEN,   CYAN,    300); // Green to Cyan
      fadeTo(CYAN,    BLUE,    400); // extra linger // Cyan to Blue
      fadeTo(BLUE,    MAGENTA, 400); // extra linger // Blue to Magenta
      fadeTo(MAGENTA, WHITE,   300); // Magenta to White
      fadeTo(WHITE,   RED,     300); // White back to Red
    }
}