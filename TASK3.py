import network
import time
from machine import Pin, PWM, ADC, time_pulse_us
import ujson
from umqtt.simple import MQTTClient

MQTT_CLIENT_ID = "esp32-kael-task3"
MQTT_BROKER = "mqtt-dashboard.com"
MQTT_USER = ""
MQTT_PASSWORD = ""
MQTT_TOPIC = "latihan3"

soil_sensor = ADC(Pin(34))
soil_sensor.atten(ADC.ATTN_11DB)
soil_sensor.width(ADC.WIDTH_12BIT)

trig = Pin(5, Pin.OUT)
echo = Pin(18, Pin.IN)

led = Pin(2, Pin.OUT)
buzzer = PWM(Pin(4))
buzzer.freq(1000)
buzzer.duty(0)

print("Connecting to WiFi", end="")
sta_if = network.WLAN(network.STA_IF)
sta_if.active(True)
sta_if.connect("Wokwi-GUEST", "")

while not sta_if.isconnected():
    print(".", end="")
    time.sleep(0.1)

print(" Connected!")

print("Connecting to MQTT server...", end="")
client = MQTTClient(
    MQTT_CLIENT_ID,
    MQTT_BROKER,
    user=MQTT_USER,
    password=MQTT_PASSWORD
)
client.connect()
print(" Connected!")

prev_status = ""

while True:
    print("Measuring plant conditions...")

    soil_raw = soil_sensor.read()
    soil_percent = int((soil_raw / 4095) * 100)

    trig.value(0)
    time.sleep_us(2)
    trig.value(1)
    time.sleep_us(10)
    trig.value(0)

    duration = time_pulse_us(echo, 1, 30000)

    distance = round((duration * 0.0343) / 2, 1) if duration > 0 else 999.0

    if soil_percent < 40:
        led.value(1)
        soil_condition = "Kering"
        led_status = "on"
    else:
        led.value(0)
        soil_condition = "Lembab"
        led_status = "off"

    if distance < 20:
        buzzer.duty(512)
        pest_status = "Hama Terdeteksi"
        buzzer_status = "on"
    else:
        buzzer.duty(0)
        pest_status = "Aman"
        buzzer_status = "off"

    data = {
        "soil_raw": soil_raw,
        "soil_moisture": soil_percent,
        "condition": soil_condition,
        "distance_cm": distance,
        "pest": pest_status,
        "led": led_status,
        "buzzer": buzzer_status
    }

    message = ujson.dumps(data)

    if message != prev_status:
        print("Updated!")
        print("Reporting to MQTT topic {}: {}".format(MQTT_TOPIC, message))
        client.publish(MQTT_TOPIC, message)
        prev_status = message
    else:
        print("No change")

    time.sleep(1)
