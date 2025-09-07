void setup() {
  pinMode(4, OUTPUT);  // Arduino pin 4 → physical pin 3
}

void loop() {
  digitalWrite(4, HIGH);  // Turn LED on
  delay(500);             // Wait 500 ms
  digitalWrite(4, LOW);   // Turn LED off
  delay(500);             // Wait 500 ms
}
