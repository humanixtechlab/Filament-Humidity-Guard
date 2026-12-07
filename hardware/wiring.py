"""Fritzing-style (breadboard view) wiring diagram for Filament Humidity Guard."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle

fig, ax = plt.subplots(figsize=(16, 10.5), dpi=150)
ax.set_xlim(0, 16)
ax.set_ylim(-1.15, 10.5)
ax.set_aspect('equal')
ax.axis('off')
fig.patch.set_facecolor('white')

PAD = '#d4af37'
Z_BOARD, Z_WIRE, Z_PAD = 2, 4, 5


def board(x, y, w, h, color, label=None, lc='white', fs=11, r=0.12):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f'round,pad=0,rounding_size={r}',
                                fc=color, ec='#222', lw=1.5, zorder=Z_BOARD))
    if label:
        ax.text(x + w / 2, y + h / 2, label, ha='center', va='center', color=lc,
                fontsize=fs, fontweight='bold', zorder=Z_BOARD + 1)


def pad(x, y, name=None, side='right', fs=8, color='white', off=0.17):
    ax.add_patch(Circle((x, y), 0.09, fc=PAD, ec='#7a6000', lw=1, zorder=Z_PAD))
    ax.add_patch(Circle((x, y), 0.035, fc='#333', zorder=Z_PAD + 1))
    if name:
        dx = off if side == 'right' else -off
        ax.text(x + dx, y, name, ha='left' if side == 'right' else 'right', va='center',
                fontsize=fs, color=color, zorder=Z_PAD, fontweight='bold')
    return (x, y)


def wire(pts, color, lw=4.5):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color='#222', lw=lw + 2, solid_capstyle='round', solid_joinstyle='round', zorder=Z_WIRE)
    ax.plot(xs, ys, color=color, lw=lw, solid_capstyle='round', solid_joinstyle='round', zorder=Z_WIRE + 0.1)
    for p in (pts[0], pts[-1]):
        ax.add_patch(Circle(p, 0.07, fc=color, ec='#222', lw=1, zorder=Z_WIRE + 0.2))



def hop(x, y, color, hcolor, r=0.17):
    """Wire crossing with NO connection: vertical wire jumps over a horizontal one."""
    import numpy as np
    ax.add_patch(Rectangle((x - 0.07, y - r - 0.01), 0.14, 2 * r + 0.02, fc='white', ec='none', zorder=Z_WIRE + 0.5))
    ax.plot([x - 0.25, x + 0.25], [y, y], color='#222', lw=6.5, zorder=Z_WIRE + 0.55, solid_capstyle='butt')
    ax.plot([x - 0.26, x + 0.26], [y, y], color=hcolor, lw=4.5, zorder=Z_WIRE + 0.56, solid_capstyle='butt')
    t = np.linspace(-np.pi / 2, np.pi / 2, 30)
    xs, ys = x - r * np.cos(t) * 0.9, y + r * np.sin(t)
    ax.plot(xs, ys, color='#222', lw=6.5, zorder=Z_WIRE + 0.6, solid_capstyle='butt')
    ax.plot(xs, ys, color=color, lw=4.5, zorder=Z_WIRE + 0.7, solid_capstyle='butt')

C = dict(VBAT='#e53935', V5='#8b0000', V33='#ffb300', GND='#212121', DHT='#00bfa5',
         SDA='#1e88e5', SCL='#43a047', SENSE='#8e24aa', BTN='#90a4ae', CELL='#ec407a', CELLN='#6d4c41')

# ---------------- Title ----------------
ax.text(8, 10.15, 'Filament Humidity Guard — Wiring Diagram', ha='center', fontsize=20,
        fontweight='bold', color='#1f4e9a')
ax.text(8, 9.75, 'Humanix Tech Lab  ·  breadboard view  ·  Rev 1.0', ha='center', fontsize=11, color='#555')

# ---------------- Battery (14500) ----------------
board(0.6, 1.0, 3.6, 0.9, '#2e7d32', '14500 Li-ion  3.7 V', fs=11, r=0.35)
ax.add_patch(Rectangle((4.2, 1.25), 0.18, 0.4, fc='#bdbdbd', ec='#222', zorder=Z_BOARD))
ax.text(4.0, 1.45, '+', fontsize=16, color='white', fontweight='bold', ha='center', va='center', zorder=3)
ax.text(0.85, 1.45, '−', fontsize=16, color='white', fontweight='bold', ha='center', va='center', zorder=3)
bat_p = (4.38, 1.45)
bat_n = (0.6, 1.45)

# ---------------- TP4056 ----------------
board(0.6, 4.2, 3.0, 2.0, '#1565c0')
ax.text(2.0, 5.7, 'TP4056', color='white', fontsize=12, fontweight='bold', ha='center', zorder=3)
ax.text(2.0, 5.35, 'USB-C charger', color='white', fontsize=9, ha='center', zorder=3)
ax.add_patch(FancyBboxPatch((0.25, 4.85), 0.5, 0.7, boxstyle='round,pad=0,rounding_size=0.1',
                            fc='#9e9e9e', ec='#222', zorder=3))
ax.text(0.5, 6.35, 'USB-C in (charging)', fontsize=8, ha='left', va='bottom', color='#333')
tp_outp = pad(3.35, 5.95, 'OUT+', 'left')
tp_bp = pad(3.35, 5.45, 'B+', 'left')
tp_bn = pad(3.35, 4.95, 'B−', 'left')
tp_outn = pad(3.35, 4.45, 'OUT−', 'left')

# ---------------- ESP32-C3 SuperMini ----------------
ex, ey, ew, eh = 7.4, 3.6, 2.2, 4.6
board(ex, ey, ew, eh, '#263238')
ax.add_patch(FancyBboxPatch((ex + 0.7, ey + eh - 0.25), 0.8, 0.5, boxstyle='round,pad=0,rounding_size=0.08',
                            fc='#9e9e9e', ec='#222', zorder=3))
ax.text(ex + ew / 2, ey + eh + 0.4, 'USB-C (coding only)', ha='center', fontsize=8.5, color='#333')
ax.add_patch(Rectangle((ex + 0.6, ey + 1.6), 1.0, 1.0, fc='#111', ec='#555', zorder=3))
ax.text(ex + ew / 2, ey + 2.1, 'ESP32\n-C3', color='#ccc', fontsize=8, ha='center', va='center', zorder=4)
ax.text(ex + ew / 2, ey + 0.35, 'SuperMini', color='white', fontsize=10, fontweight='bold', ha='center', zorder=3)
left = ['5V', 'GND', '3V3', '4', '3', '2', '1', '0']
right = ['5', '6', '7', '8', '9', '10', '20', '21']
E = {}
for i, n in enumerate(left):
    E['L' + n] = pad(ex + 0.2, ey + eh - 0.75 - i * 0.45, n, 'right')
for i, n in enumerate(right):
    E['R' + n] = pad(ex + ew - 0.2, ey + eh - 0.75 - i * 0.45, n, 'left')

# ---------------- DHT22 module ----------------
dx0, dy0 = 13.0, 5.6
board(dx0, dy0, 1.9, 2.6, '#eceff1', r=0.1)
for i in range(6):
    for j in range(4):
        ax.add_patch(Rectangle((dx0 + 0.3 + j * 0.35, dy0 + 0.9 + i * 0.25), 0.2, 0.13, fc='#b0bec5', zorder=3))
ax.text(dx0 + 0.95, dy0 + 2.85, 'DHT22 module', ha='center', fontsize=10.5, fontweight='bold')
d_vcc = pad(dx0 - 0.2, dy0 + 0.75, 'VCC (+)', 'right', color='#222', off=0.32)
d_dat = pad(dx0 - 0.2, dy0 + 0.45, 'DATA (OUT)', 'right', color='#222', off=0.32)
d_gnd = pad(dx0 - 0.2, dy0 + 0.15, 'GND (−)', 'right', color='#222', off=0.32)
ax.add_patch(Rectangle((dx0 - 0.3, dy0 + 0.0), 0.22, 0.9, fc='#333', zorder=Z_BOARD + 0.5))

# ---------------- OLED 0.91" ----------------
ox0, oy0 = 12.9, 1.2
board(ox0, oy0, 2.5, 2.5, '#0d47a1')
ax.add_patch(Rectangle((ox0 + 0.35, oy0 + 0.25), 1.95, 1.45, fc='#000', ec='#555', zorder=3))
ax.text(ox0 + 1.32, oy0 + 0.97, '45% RH\n27.4°C', color='#4fc3f7', fontsize=9, ha='center', va='center',
        family='monospace', zorder=4)
ax.text(ox0 + 1.25, oy0 - 0.3, '0.96" OLED  128×64  I²C', ha='center', fontsize=10.5, fontweight='bold')
oled = {}
for i, n in enumerate(['GND', 'VCC', 'SCL', 'SDA']):
    oled[n] = pad(ox0 + 0.55 + i * 0.5, oy0 + 2.2, None)
    ax.text(ox0 + 0.55 + i * 0.5, oy0 + 2.0, n, fontsize=6.5, color='white', ha='center', va='center', zorder=6)

# ---------------- Button ----------------
bx, by = 10.6, 0.7
board(bx, by, 0.9, 0.9, '#424242', r=0.05)
ax.add_patch(Circle((bx + 0.45, by + 0.45), 0.28, fc='#c62828', ec='#222', zorder=3))
ax.text(bx + 0.45, by - 0.25, 'Push button\n(wake / setup)', ha='center', va='top', fontsize=9)
b1 = pad(bx + 0.12, by + 0.95)
b2 = pad(bx + 0.78, by + 0.95)

# ---------------- Diode 1N5819 ----------------
dd_x, dd_y = 5.2, 7.2
ax.add_patch(Rectangle((dd_x, dd_y - 0.15), 0.9, 0.3, fc='#212121', ec='#000', zorder=Z_PAD))
ax.add_patch(Rectangle((dd_x + 0.72, dd_y - 0.15), 0.1, 0.3, fc='#e0e0e0', zorder=Z_PAD + 0.1))
ax.text(dd_x + 0.45, dd_y + 0.3, '1N5819', ha='center', fontsize=9, fontweight='bold')
ax.text(dd_x + 0.45, dd_y - 0.45, 'stripe → ESP 5V', ha='center', fontsize=7.5, color='#555')
d_a = (dd_x - 0.05, dd_y)
d_k = (dd_x + 0.95, dd_y)


def resistor(x, y, label, vertical=True):
    if vertical:
        ax.plot([x, x], [y - 0.55, y + 0.55], color='#9e9e9e', lw=2, zorder=Z_PAD)
        ax.add_patch(FancyBboxPatch((x - 0.11, y - 0.3), 0.22, 0.6, boxstyle='round,pad=0,rounding_size=0.08',
                                    fc='#d7b98e', ec='#6d4c41', zorder=Z_PAD + 0.1))
        for k, c in enumerate(['#8d6e63', '#000', '#43a047', '#d4af37']):  # brown black green gold = 1M
            ax.add_patch(Rectangle((x - 0.11, y + 0.18 - k * 0.12), 0.22, 0.05, fc=c, zorder=Z_PAD + 0.2))
        ax.text(x + 0.2, y, label, fontsize=8, va='center', fontweight='bold')
        return (x, y + 0.55), (x, y - 0.55)


# Divider R1 (top) / R2 (bottom) + C1
r1_t, r1_b = resistor(5.4, 4.6, 'R1 1MΩ')
r2_t, r2_b = resistor(5.4, 2.9, 'R2 1MΩ')
ax.add_patch(Circle((6.4, 3.75), 0.18, fc='#fbc02d', ec='#7a6000', zorder=Z_PAD))
ax.text(6.4, 3.42, 'C1\n104', fontsize=7.5, va='top', ha='left', fontweight='bold')
c_t, c_b = (6.4, 3.95), (6.4, 3.25)
ax.plot([6.32, 6.32], [3.57, 3.25], color='#9e9e9e', lw=2, zorder=Z_PAD - 0.1)
ax.plot([6.48, 6.48], [3.93, 4.15], color='#9e9e9e', lw=2, zorder=Z_PAD - 0.1)

# ---------------- Wires ----------------
# Battery
wire([bat_p, (4.9, 1.45), (4.9, 5.45), tp_bp], C['CELL'])
wire([bat_n, (0.35, 1.45), (0.35, 3.6), (4.6, 3.6), (4.6, 4.95), tp_bn], C['CELLN'])
# OUT+ -> VBAT node -> diode + R1
wire([tp_outp, (4.3, 5.95), (4.3, 7.2), d_a], C['VBAT'])
wire([(4.3, 6.6), (5.4, 6.6), (5.4, 5.15)], C['VBAT'])
# diode -> ESP 5V
wire([d_k, (6.95, 7.2), (6.95, E['L5V'][1]), E['L5V']], C['V5'])
# OUT- -> ESP GND
wire([tp_outn, (4.0, 4.45), (4.0, 3.1), (4.75, 3.1), (4.75, 2.1), (7.25, 2.1), (7.25, E['LGND'][1]), E['LGND']], C['GND'])
# R1 bottom -> R2 top (tap) -> GPIO1
wire([r1_b, r2_t], C['SENSE'], lw=3)
wire([(5.4, 3.75), (6.0, 3.75)], C['SENSE'], lw=3)
wire([(6.0, 3.75), (6.0, 4.25), (6.5, 4.25), (6.5, 4.15)], C['SENSE'], lw=3)
wire([(6.0, 4.25), (6.75, 4.25), (6.75, E['L1'][1]), E['L1']], C['SENSE'])
# R2 bottom + C1 bottom -> GND rail
wire([r2_b, (5.4, 2.1)], C['GND'], lw=3)
wire([(6.32, 3.25), (6.32, 2.1)], C['GND'], lw=3)
# ESP 3V3 -> DHT VCC and OLED VCC
wire([E['L3V3'], (6.6, E['L3V3'][1]), (6.6, 9.15), (12.2, 9.15), (12.2, d_vcc[1]), d_vcc], C['V33'])
wire([(12.2, d_vcc[1]), (12.2, 4.3), (oled['VCC'][0], 4.3), oled['VCC']], C['V33'])
# GND to DHT and OLED (from ESP GND via bottom rail)
wire([(7.25, 2.1), (11.9, 2.1), (11.9, 4.0), (oled['GND'][0], 4.0), oled['GND']], C['GND'])
wire([(11.9, 4.0), (11.9, d_gnd[1]), d_gnd], C['GND'])
# DHT data -> GPIO10
wire([E['R10'], (11.0, E['R10'][1]), (11.0, d_dat[1]), d_dat], C['DHT'])
# I2C
wire([E['R6'], (10.4, E['R6'][1]), (10.4, 4.9), (oled['SDA'][0], 4.9), oled['SDA']], C['SDA'])
wire([E['R7'], (10.1, E['R7'][1]), (10.1, 4.6), (oled['SCL'][0], 4.6), oled['SCL']], C['SCL'])
# Button: GPIO3 and GND
wire([E['L3'], (6.95, E['L3'][1]), (6.95, 2.6), (10.72, 2.6), b1], C['BTN'])
wire([b2, (11.38, 2.1)], C['GND'])

# crossings without connection
hop(6.6, 7.2, C['V33'], C['V5'])
hop(12.2, d_dat[1], C['V33'], C['DHT'], r=0.12)
hop(12.2, d_gnd[1], C['V33'], C['GND'], r=0.12)
# ---------------- Legend ----------------
leg = [('VBAT (battery, before diode)', C['VBAT']), ('5V pin only (after diode)', C['V5']),
       ('3.3V pin → OLED + DHT22', C['V33']), ('GND', C['GND']), ('Battery + (cell)', C['CELL']), ('Battery − (cell)', C['CELLN']),
       ('BAT_SENSE → GPIO1', C['SENSE']), ('DHT data → GPIO10', C['DHT']),
       ('SDA → GPIO6', C['SDA']), ('SCL → GPIO7', C['SCL']), ('Button → GPIO3', C['BTN'])]
for i, (t, c) in enumerate(leg):
    x = 0.0 + (i % 6) * 2.85
    y = -0.6 if i >= 6 else -0.3
    ax.plot([x, x + 0.35], [y, y], color='#222', lw=6.5, solid_capstyle='round')
    ax.plot([x, x + 0.35], [y, y], color=c, lw=4.5, solid_capstyle='round')
    ax.text(x + 0.5, y, t, va='center', fontsize=8)

ax.text(8, -0.95, 'Wires that cross with a little hop are NOT connected. A dot (●) means joined.  5V and 3.3V are separate supplies.', ha='center', fontsize=9.5, color='#333', style='italic')
plt.savefig('FHG_Wiring_Diagram.png', bbox_inches='tight', facecolor='white')
plt.savefig('FHG_Wiring_Diagram.svg', bbox_inches='tight', facecolor='white')
print('ok')
