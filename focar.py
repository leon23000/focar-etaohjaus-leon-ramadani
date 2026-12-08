# FoCarin liikkumisfunktiot

from machine import Pin, PWM
from time import sleep

# Moottori A
e1 = PWM(Pin(28))
m1 = Pin(27, Pin.OUT)

# Moottori B
e2 = PWM(Pin(26))
m2 = Pin(22, Pin.OUT)

# PWM-taajuus
e1.freq(1000)
e2.freq(1000)

# Moottoreiden tehot
ajoTeho = 65535
kaannosTeho = 65535

# Ajoajat sec
ajoAika = 0.7
kaannosAika = 0.7

# Pysäytetään moottorit
def pysayta():
    e1.duty_u16(0)
    e2.duty_u16(0)

# Moottoreiden ohjaus
def aja(suunta1, suunta2, teho, aika):
    m1.value(suunta1)
    m2.value(suunta2)

    try:
        e1.duty_u16(teho)
        e2.duty_u16(teho)
        sleep(aika)
    finally:
        pysayta()

# Eteenpäin
def eteen(aika=ajoAika):
    aja(0, 1, ajoTeho, aika)

# Taaksepäin
def taakse(aika=ajoAika):
    aja(1, 0, ajoTeho, aika)

# Vasemmalle
def vasemmalle(aika=kaannosAika):
    aja(0, 0, kaannosTeho, aika)

# Oikealle
def oikealle(aika=kaannosAika):
    aja(1, 1, kaannosTeho, aika)

# Varmistetaan, että moottorit ovat pysähdyksissä
pysayta()