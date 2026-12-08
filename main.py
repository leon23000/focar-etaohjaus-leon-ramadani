# 6. Harjoitus: FoCarin etäohjaus

import network
import time
import dht
import machine
import socket

from umqtt.simple import MQTTClient
from config import SSID, PASSWORD, OPISKELIJATUNNUS
from focar import eteen, taakse, vasemmalle, oikealle, pysayta

# MQTT-broker ja aiheet
BROKER = "iot.research.hamk.fi"

TOPIC_LAMPOTILA = ("HAMK/Fo/DHT22/" + OPISKELIJATUNNUS + "/lampotila").encode()
TOPIC_KOSTEUS = ("HAMK/Fo/DHT22/" + OPISKELIJATUNNUS + "/kosteus").encode()

# Otetaan DHT22-anturi ja LED käyttöön
sensor = dht.DHT22(machine.Pin(21))
led = machine.Pin("LED", machine.Pin.OUT)
led.off()

# Yhdistetään hotspot-verkkoon
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(SSID, PASSWORD)

print("Yhdistetään verkkoon...")

while not wlan.isconnected():
    time.sleep(1)

ip = wlan.ifconfig()[0]

print("Yhdistetty verkkoon!")
print("IP-osoite:", ip)

# Luodaan MQTT-asiakas
client = MQTTClient(
    ("dht22-" + OPISKELIJATUNNUS).encode(),
    BROKER,
    keepalive=60
)

# Luodaan HTTP-palvelin
addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]

server = socket.socket()
server.bind(addr)
server.listen(1)

print("HTTP-palvelin käynnissä")
print("Avaa selaimessa: http://" + ip)

# Luodaan HTML-sivu
html = """
<html>
<head>
    <meta charset="UTF-8">
</head>
<body>
    <h1>FoCarin etäohjaus</h1>
    <p>IP-osoite: """ + ip + """</p>

    <p><a href="/eteen"><button>Eteen</button></a></p>

    <p>
        <a href="/vasemmalle"><button>Vasemmalle</button></a>
        <a href="/pysayta"><button>Pysäytä</button></a>
        <a href="/oikealle"><button>Oikealle</button></a>
    </p>

    <p><a href="/taakse"><button>Taakse</button></a></p>

    <hr>

    <p><a href="/mittaa"><button>Lähetä mittausarvot</button></a></p>
</body>
</html>
"""

# Vastaanotetaan HTTP-pyyntöjä
while True:

    conn, addr = server.accept()

    request = conn.recv(1024).decode()

    # Ajetaan eteenpäin
    if "GET /eteen " in request:
        print("Ajetaan eteenpäin")
        eteen()

    # Ajetaan taaksepäin
    elif "GET /taakse " in request:
        print("Ajetaan taaksepäin")
        taakse()

    # Käännytään vasemmalle
    elif "GET /vasemmalle " in request:
        print("Käännytään vasemmalle")
        vasemmalle()

    # Käännytään oikealle
    elif "GET /oikealle " in request:
        print("Käännytään oikealle")
        oikealle()

    # Pysäytetään FoCar
    elif "GET /pysayta " in request:
        pysayta()
        print("FoCar pysäytetty")

    # Mitataan ja lähetetään anturin arvot
    elif "GET /mittaa " in request:

        print("-------------------------")
        print("Mittauspainiketta painettu")

        led.on()

        sensor.measure()

        lampotila = sensor.temperature()
        kosteus = sensor.humidity()

        print("Lämpötila:", lampotila, "°C")
        print("Kosteus:", kosteus, "%")

        client.connect()

        client.publish(TOPIC_LAMPOTILA, str(lampotila).encode())
        print("MQTT: Lämpötila lähetetty")

        client.publish(TOPIC_KOSTEUS, str(kosteus).encode())
        print("MQTT: Kosteus lähetetty")

        client.disconnect()

        time.sleep(2)
        led.off()

        print("LED sammutettu")

    # Lähetetään HTML-sivu selaimeen
    conn.send("HTTP/1.1 200 OK\r\n")
    conn.send("Content-Type: text/html\r\n\r\n")
    conn.send(html)

    conn.close()