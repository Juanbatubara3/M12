import network
import time
import math
import ujson
from machine import Pin, ADC
from umqtt.simple import MQTTClient

MQTT_CLIENT_ID = "esp32-m11-task2-2026"
MQTT_BROKER = "broker.hivemq.com"
MQTT_TOPIC = "lamp2"

led = Pin(2, Pin.OUT)
ldr = ADC(Pin(34))
ldr.atten(ADC.ATTN_11DB)

GAMMA = 0.7
RL10 = 50000
VCC = 3.3
FIXED_RESISTOR = 10000

sta_if = network.WLAN(network.STA_IF)
sta_if.active(True)
sta_if.connect("Wokwi-GUEST", "")

while not sta_if.isconnected():
    time.sleep(0.1)

print("WiFi Connected")

client = MQTTClient(MQTT_CLIENT_ID, MQTT_BROKER)
client.connect()

print("MQTT Connected")

previous_status = ""

while True:
    analog_value = ldr.read()
    voltage = analog_value * VCC / 4095

    if voltage >= 3.29:
        lux = 0
    else:
        resistance = FIXED_RESISTOR * voltage / (VCC - voltage)
        lux = (RL10 * (10 ** GAMMA) / resistance) ** (1 / GAMMA)

    if lux >= 500:
        led.on()
        status = "LED ON"
    else:
        led.off()
        status = "LED OFF"

    data = {
        "lux": round(lux, 2),
        "status": status
    }

    message = ujson.dumps(data)

    if status != previous_status:
        client.publish(MQTT_TOPIC, message.encode())
        previous_status = status

    print(message)
    time.sleep(1)
