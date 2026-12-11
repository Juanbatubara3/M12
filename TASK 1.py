import network
import time
from machine import Pin
from umqtt.simple import MQTTClient

MQTT_CLIENT_ID = "esp32-m11-task1-20"
MQTT_BROKER = "broker.hivemq.com"
MQTT_USER = ""
MQTT_PASSWORD = ""
MQTT_TOPIC = "lamp1"

led = Pin(21, Pin.OUT)
button = Pin(4, Pin.IN, Pin.PULL_UP)

led_state = 0
previous_button = 1

sta_if = network.WLAN(network.STA_IF)
sta_if.active(True)
sta_if.connect("Wokwi-GUEST", "")

while not sta_if.isconnected():
    time.sleep(0.1)

print("WiFi Connected")

client = MQTTClient(
    MQTT_CLIENT_ID,
    MQTT_BROKER,
    user=MQTT_USER,
    password=MQTT_PASSWORD
)

client.connect()
print("MQTT Connected")

led.value(led_state)
client.publish(MQTT_TOPIC, b"LED OFF")

while True:
    current_button = button.value()

    if current_button == 0 and previous_button == 1:
        time.sleep_ms(50)

        if button.value() == 0:
            led_state = 1 - led_state
            led.value(led_state)

            if led_state == 1:
                message = b"LED ON"
            else:
                message = b"LED OFF"

            client.publish(MQTT_TOPIC, message)
            print("Status:", message)

            while button.value() == 0:
                time.sleep_ms(10)

    previous_button = current_button
    time.sleep_ms(20)
