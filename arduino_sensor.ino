const int trigPin = 9;
const int echoPin = 10;
const int ldrPin = A0;

void setup() {
  Serial.begin(9600);
  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
}

void loop() {
  // --- Distance measurement ---
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);

  long duration = pulseIn(echoPin, HIGH);
  float distance = duration * 0.034 / 2; // Distance in centimeters

  // --- Light intensity measurement ---
  int lightLevel = analogRead(ldrPin); // Value range 0-1023

  // --- Serial Monitor output ---
  Serial.print(distance);
  Serial.print(",");
  Serial.println(lightLevel);

  delay(500); // Wait 0.5 seconds before next measurement
}