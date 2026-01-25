#include <Servo.h>
#include <DHT.h>

// ----- Pins -----
#define SERVO_PIN 9
#define RED_LED 4
#define GREEN_LED 5
#define BLUE_LED 6
#define DHTPIN 2
#define DHTTYPE DHT11
#define BUZZER_PIN 8

Servo scanner;
DHT dht(DHTPIN, DHTTYPE);

// ----- Temperature thresholds -----
const float HEAT_THRESHOLD = 27.0; // °C
const float MAX_TEMP = 45.0;

// ----- Servo vars -----
int angle = 30;
int step = 2;

// ----- Blink vars -----
unsigned long lastBlink = 0;
bool blueState = LOW;

void setup() {
  scanner.attach(SERVO_PIN);

  pinMode(RED_LED, OUTPUT);
  pinMode(GREEN_LED, OUTPUT);
  pinMode(BLUE_LED, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);

  Serial.begin(9600);
  dht.begin();

  // Start idle
  digitalWrite(GREEN_LED, HIGH);
  digitalWrite(RED_LED, LOW);
  digitalWrite(BLUE_LED, LOW);
  digitalWrite(BUZZER_PIN, LOW);
}

void loop() {
  scanServo();
  handleTemperature();
}

// ---------------- FUNCTIONS ----------------

void scanServo() {
  scanner.write(angle);
  angle += step;

  if (angle >= 150 || angle <= 30) {
    step = -step;
  }

  delay(15); // servo stability
}

void handleTemperature() {
  float tempC = dht.readTemperature();

  if (isnan(tempC)) return; // ignore bad reads

  Serial.print("Temp: ");
  Serial.println(tempC);

  if (tempC < HEAT_THRESHOLD) {
    // ----- IDLE -----
    digitalWrite(GREEN_LED, HIGH);
    digitalWrite(RED_LED, LOW);
    digitalWrite(BLUE_LED, LOW);
    digitalWrite(BUZZER_PIN, LOW);
  } else {
    // ----- HEAT DETECTED -----
    digitalWrite(GREEN_LED, LOW);
    digitalWrite(RED_LED, HIGH);
    blinkBlue(tempC);
  }
}

void blinkBlue(float temp) {
  unsigned long now = millis();

  int blinkDelay = map(
    constrain(temp, HEAT_THRESHOLD, MAX_TEMP),
    HEAT_THRESHOLD, MAX_TEMP,
    900, 150
  );

  if (now - lastBlink >= blinkDelay) {
    lastBlink = now;
    blueState = !blueState;
    digitalWrite(BLUE_LED, blueState);
    digitalWrite(BUZZER_PIN, blueState);
  }
}

