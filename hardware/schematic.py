import schemdraw
import schemdraw.elements as elm

schemdraw.config(fontsize=11, lw=1.6, font='DejaVu Sans')
BLUE = '#1f4e9a'
GRAY = '#555555'
RED = '#c0392b'


def tag(d, at, name, left=False, color='black'):
    t = elm.Tag(width=1.9).at(at).label(name, fontsize=9.5, color=color)
    d.add(t.left() if left else t.right())


def stub_tag(d, anchor, name, left=False, n=0.7, color='black'):
    ln = elm.Line().at(anchor)
    d.add(ln.left(n) if left else ln.right(n))
    tag(d, d.here, name, left, color)


with schemdraw.Drawing(file='FHG_Schematic.svg', show=False) as d:
    d.config(unit=2.4)

    # ================= POWER & CHARGING =================
    tp = elm.Ic(pins=[
        elm.IcPin(name='B−', side='left', anchorname='BN'),
        elm.IcPin(name='B+', side='left', anchorname='BP'),
        elm.IcPin(name='OUT−', side='right', anchorname='ON'),
        elm.IcPin(name='OUT+', side='right', anchorname='OP'),
    ], edgepadW=0.9, edgepadH=0.6, pinspacing=1.6, w=3.0, leadlen=0.6
    ).right().at((3, 6)).label('U1  TP4056 USB-C\ncharger + protection', loc='bottom', ofst=0.25, fontsize=9.5)
    d.add(tp)
    d.add(elm.Label().at((tp.center[0], tp.center[1] + 2.0)).label('USB-C 5 V (charging only)', fontsize=9, color=GRAY))

    d.add(elm.Line().at(tp.BP).left(1.3))
    bp = d.here
    d.add(elm.Line().at(tp.BN).left(1.3))
    bn = d.here
    d.add(elm.BatteryCell().endpoints(bp, bn)
          .label('BT1\n14500 Li-ion\n3.7 V, 500 mAh', loc='bottom', ofst=0.35, fontsize=9).reverse())

    # OUT- -> GND
    d.add(elm.Line().at(tp.ON).right(0.45))
    d.add(elm.Ground())

    # OUT+ -> VBAT node -> D1 -> ESP 5V
    d.add(elm.Line().at(tp.OP).right(1.5))
    vbat = d.here
    d.add(elm.Dot())
    d.add(elm.Label().at((vbat[0] - 0.75, vbat[1] + 0.3)).label('VBAT', fontsize=9, color=RED))
    d.add(elm.Schottky().right().label('D1  1N5819', fontsize=9))
    d.add(elm.Line().right(0.5))
    tag(d, d.here, '+5V_IN', color=RED)

    # Battery-sense divider (taken BEFORE the diode)
    d.add(elm.Resistor().at(vbat).down().label('R1\n1 MΩ', loc='bottom', fontsize=9))
    tap = d.here
    d.add(elm.Dot())
    d.add(elm.Resistor().down().label('R2\n1 MΩ', loc='bottom', fontsize=9))
    d.add(elm.Ground())
    d.add(elm.Line().at(tap).right(1.6))
    cn = d.here
    d.add(elm.Dot())
    d.add(elm.Capacitor().down().label('C1\n100 nF', loc='bottom', fontsize=9))
    d.add(elm.Ground())
    d.add(elm.Line().at(cn).right(0.6))
    tag(d, d.here, 'BAT_SENSE')

    # ================= MCU =================
    mcu = elm.Ic(pins=[
        elm.IcPin(name='GPIO3', side='left', anchorname='G3'),
        elm.IcPin(name='GPIO1 (ADC)', side='left', anchorname='G1'),
        elm.IcPin(name='GND', side='left', anchorname='GND'),
        elm.IcPin(name='3V3', side='left', anchorname='V33'),
        elm.IcPin(name='5V', side='left', anchorname='V5'),
        elm.IcPin(name='GPIO8 (LED)', side='right', anchorname='G8'),
        elm.IcPin(name='GPIO7 (SCL)', side='right', anchorname='G7'),
        elm.IcPin(name='GPIO6 (SDA)', side='right', anchorname='G6'),
        elm.IcPin(name='GPIO10', side='right', anchorname='G10'),
    ], edgepadW=1.0, edgepadH=0.5, pinspacing=1.0, w=4.6, leadlen=0.6
    ).right().at((17.5, 6.5)).label('U2  ESP32-C3 SuperMini', loc='bottom', ofst=0.25, fontsize=10)
    d.add(mcu)
    d.add(elm.Label().at((mcu.center[0], mcu.center[1] + 3.2)).label('USB-C: programming only', fontsize=9, color=GRAY))

    stub_tag(d, mcu.V5, '+5V_IN', left=True, color=RED)
    stub_tag(d, mcu.V33, '+3V3', left=True, color=RED)
    d.add(elm.Line().at(mcu.GND).left(0.7))
    d.add(elm.Ground())
    stub_tag(d, mcu.G1, 'BAT_SENSE', left=True)
    stub_tag(d, mcu.G3, 'BTN', left=True)
    stub_tag(d, mcu.G10, 'DHT_DATA')
    stub_tag(d, mcu.G6, 'SDA')
    stub_tag(d, mcu.G7, 'SCL')
    d.add(elm.Line().at(mcu.G8).right(0.7))
    d.add(elm.Label().at((mcu.G8[0] + 0.8, mcu.G8[1])).label('on-board LED', halign='left', fontsize=9, color=GRAY))

    # ================= DHT22 =================
    dht = elm.Ic(pins=[
        elm.IcPin(name='GND', side='left', anchorname='GND'),
        elm.IcPin(name='DATA', side='left', anchorname='DAT'),
        elm.IcPin(name='VCC', side='left', anchorname='VCC'),
    ], edgepadW=0.6, edgepadH=0.4, pinspacing=1.0, w=2.4, leadlen=0.6
    ).right().at((4.2, -2.6)).label('U3  DHT22 module\n(temp + humidity)', loc='bottom', ofst=0.25, fontsize=9.5)
    d.add(dht)
    stub_tag(d, dht.VCC, '+3V3', left=True, color=RED)
    stub_tag(d, dht.DAT, 'DHT_DATA', left=True)
    d.add(elm.Line().at(dht.GND).left(0.7))
    d.add(elm.Ground())

    # ================= OLED =================
    oled = elm.Ic(pins=[
        elm.IcPin(name='SDA', side='left', anchorname='SDA'),
        elm.IcPin(name='SCL', side='left', anchorname='SCL'),
        elm.IcPin(name='GND', side='left', anchorname='GND'),
        elm.IcPin(name='VCC', side='left', anchorname='VCC'),
    ], edgepadW=0.6, edgepadH=0.4, pinspacing=1.0, w=2.8, leadlen=0.6
    ).right().at((13.5, -2.6)).label('U4  0.96" OLED 128×64\nSSD1306 I²C  (0x3C)', loc='bottom', ofst=0.25, fontsize=9.5)
    d.add(oled)
    stub_tag(d, oled.VCC, '+3V3', left=True, color=RED)
    d.add(elm.Line().at(oled.GND).left(0.7))
    d.add(elm.Ground())
    stub_tag(d, oled.SCL, 'SCL', left=True)
    stub_tag(d, oled.SDA, 'SDA', left=True)

    # ================= BUTTON =================
    d.add(elm.Line().at((22.0, -1.6)).right(0.01))
    tag(d, (22.2, -1.6), 'BTN', left=True)
    d.add(elm.Line().at((22.2, -1.6)).right(0.6))
    d.add(elm.Button().down().label('SW1\nwake / setup', loc='bottom', fontsize=9))
    d.add(elm.Ground())
    d.add(elm.Label().at((22.6, -5.4)).label('internal pull-up\n(INPUT_PULLUP)', fontsize=8.5, color=GRAY))

    # ================= Title block / notes =================
    d.add(elm.Label().at((12, 13.4)).label(
        'Filament Humidity Guard — Circuit Schematic', fontsize=17, color=BLUE))
    d.add(elm.Label().at((12, 12.7)).label(
        'Humanix Tech Lab  ·  Rev 1.0  ·  Dec 2026  ·  Firmware v1.4', fontsize=10, color=GRAY))

    notes = ('NOTES\n'
             '1. Same net name = connected (e.g. all SDA tags are one wire).\n'
             '2. D1 stops USB 5 V back-feeding the battery when the ESP32 USB is plugged in for coding.\n'
             '3. R1/R2 halve VBAT (4.2 V → 2.1 V) for the ADC; C1 steadies the reading. Draws ≈2 µA.\n'
             '4. No power switch: device lives in deep sleep; SW1 wakes the display.\n'
             '5. Remove the red power LED on the ESP32 board to save battery.')
    d.add(elm.Label().at((-1.5, -7.6)).label(notes, halign='left', valign='top', fontsize=9))
