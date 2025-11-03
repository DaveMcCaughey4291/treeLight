#! /usr/bin/env python3

from gpiozero import LEDBoard
from gpiozero.tools import random_values
from signal import pause
import paho.mqtt.client as mqtt
import signal
import sys
import json

HOST = "Home-Server.local"
CONTROL_TOPIC = "homeassistant/switch/mancavetreelight/set"
STATE_TOPIC = "homeassistant/switch/mancavetreelight/state"
DISCOVER_TOPIC = "homeassistant/switch/mancavetreelight/config"
DISCOVER_PAYLOAD = {
    "name": "Mancave Tree Light",
    "state_topic": STATE_TOPIC,
    "command_topic": CONTROL_TOPIC,
    "unique_id": "mancave_tree_light"
}
STATUS = "ON"

def CleanExit():
    global broker
    broker.publish(DISCOVER_TOPIC, "")
    broker.loop_stop()
    sys.exit

def on_message(client, userdata, message):
    global STATUS
    global broker
    msg = str(message.payload.decode('utf-8'))
    if msg=="ON" or msg=="OFF":
        if msg != STATUS:
            STATUS = msg
            broker.publish(STATE_TOPIC, STATUS)

def on_connect(client, userdata, flags, reason_code, properties):
    print(f"Connected with result code {reason_code}")
    client.subscribe(CONTROL_TOPIC)

broker = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
broker.on_message = on_message
broker.on_connect = on_connect
broker.connect(HOST, 1883, 60)
broker.loop_start()
broker.publish(DISCOVER_TOPIC, json.dumps(DISCOVER_PAYLOAD))
broker.publish(STATE_TOPIC, "ON")
broker.publish(CONTROL_TOPIC, "ON")

tree = LEDBoard(*range(2,28),pwm=True)
signal.signal(signal.SIGTERM, CleanExit)

while True:
    if STATUS == "ON":
        for led in tree:
            led.source_delay = 0.1
            led.source = random_values()
    else:
        for led in tree:
            led.source = None
        tree.off()

