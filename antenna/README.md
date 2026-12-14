# How the NFC card antenna is calculated

Last updated 2026-12-14. Images in `img/` are rendered from the [interactive version of this doc](https://claude.ai/artifact/SKTTtaUgC8LHXquE8Vekae).

The card's coil has to resonate at 13.56 MHz with the chip's 50 pF. That fixes a target of 2.76 µH. A 4-turn, 80 × 48 mm spiral with 0.8 mm traces and 0.4 mm gaps gives about 2.47 µH, and a 3 to 6 pF trim capacitor makes up the difference. Every number below is worked out by hand from the same inputs as the calculator, [`antenna_calc.py`](antenna_calc.py).

## How the card works

The card has no battery. Everything it does runs on energy taken from the phone's magnetic field.

1. The phone drives its own NFC coil with a 13.56 MHz current, which makes an alternating magnetic field a few centimetres deep.
2. Some of that field passes through the card's coil. A changing magnetic flux through a loop induces a voltage in it (Faraday's law), so the card coil becomes a small AC source.
3. The NT3H2111 rectifies that AC voltage to DC and powers itself from it. Its energy-harvesting output can also light the LED.
4. To answer, the chip switches an internal load on and off in time with its data (load modulation). That changes how much energy the card draws from the field.
5. The phone sees those changes as tiny dips in its own coil current, decodes them, and reads the NDEF record that holds your URL.

The coil only delivers useful voltage if it resonates with the chip's capacitance at exactly the phone's frequency. At resonance the coil's reactance and the capacitor's reactance cancel. The induced voltage then rises by the circuit's Q instead of being lost across an uncancelled reactance. Off resonance, the same coil gives a fraction of the voltage, and the phone may not wake the chip at all. That's why the whole calculation is about landing one inductance value.

![The phone's field powers the card, and the card answers by changing its load](img/01-energy-data-path.png)

<sub>energy and data path · phone to card and back</sub>

The two highlighted boxes are the antenna: the coil and the capacitance it resonates with. Everything that follows is about sizing them.

## Step 1: Find the inductance the coil needs

The 2.76 µH target comes from two published numbers and one circuit law. The frequency is 13.56 MHz because the NFC standard requires it. The capacitance is 50 pF because NXP's datasheet says so. The law is that a coil and capacitor give the chip the most voltage when ω²LC = 1. Each piece is shown below, so nothing has to be taken on trust.

### Input 1: the frequency, 13.56 MHz, set by the standard

The NT3H2111 is an ISO/IEC 14443 Type A tag ([NXP datasheet](https://www.nxp.com/docs/en/data-sheet/NT3H2111_2211.pdf), section 2.1). ISO/IEC 14443-2, clause 6.1, says the reader's field “shall be 13,56 MHz ± 7 kHz” ([standard sample](https://cdn.standards.iteh.ai/samples/66288/402d789d691e47309c6db0c954609355/ISO-IEC-14443-2-2016.pdf)). Every phone transmits at that frequency, so f is fixed, not chosen. The ±7 kHz tolerance is 0.05%, far smaller than anything else in this design, so we treat it as exact.

### Input 2: the capacitance, 50 pF, set by the chip

The same datasheet lists “Input capacitance of 50 pF” in section 2.1 and repeats “50 pF input capacitance” for each part in Table 1 (ordering information). This is a capacitor NXP builds into the chip between its two antenna pins, LA and LB. Because it is inside the chip, the antenna can be a bare coil. The 50 pF is a nominal value: the first pages give no tolerance, so expect a few percent of part-to-part spread. That spread is one reason the board has a trim capacitor and gets measured (Steps 5 and 6).

### The law: why the coil must resonate with that capacitance

On the card, the phone's field induces a voltage E inside the coil itself. That makes the card a series loop: the induced voltage E, the coil's inductance L, the copper's resistance R, and the chip's capacitance C, all in one ring. The chip runs on the voltage across C, called V\_C. So we want the L that makes V\_C as large as possible for a given E.

**Each part's voltage–current rule.** These are the definitions of inductance, capacitance and resistance:

```math
v_L = L\,\frac{di}{dt}, \qquad i = C\,\frac{dv_C}{dt}, \qquad v_R = R\,i
```

**Turn them into AC rules.** At a single frequency every voltage and current is a sine wave. Writing a sine wave as a complex number (a phasor), taking d/dt is the same as multiplying by jω, where ω = 2πf and j = √−1. So the three rules become V\_L = jωL·I, I = jωC·V\_C, and V\_R = R·I. The j means a 90° shift between voltage and current.

**Add up the loop.** Kirchhoff's voltage law says the induced voltage equals the sum of the drops around the ring:

```math
E = R\,I + j\omega L\,I + V_C
```

**Replace the current with the capacitor rule,** I = jωC·V\_C:

```math
E = V_C\left(1 - \omega^2 LC + j\,\omega RC\right)
```

**Divide to get the gain** from induced voltage to chip voltage:

```math
\left|\frac{V_C}{E}\right| = \frac{1}{\sqrt{\left(1-\omega^2 LC\right)^2 + \left(\omega RC\right)^2}}
```

**Find the maximum.** The bottom of that fraction is a sum of two squares. The second, (ωRC)², is tiny because R is about 1 to 2 Ω. The first is zero, its smallest possible value, when ω²LC = 1. So the chip voltage peaks there.

**How big is the peak?** With ω²LC = 1, the gain is 1 / (ωRC). Since ω²LC = 1 means 1/(ωC) = ωL, this is ωL / R, which is exactly the Q from Step 4. At resonance the chip sees Q times the induced voltage. Off resonance the (1 − ω²LC)² term grows fast and the gain collapses. The chart shows this for an example loaded Q of 30: 10% too much inductance cuts the voltage to about a third.

![Tuned to 13.56 MHz, the chip gets about 3 times the voltage of a coil 10% off](img/02-resonance-gain.png)

<sub>computed from |V_C/E| = 1 / √((1 − ω²LC)² + (ωRC)²) · Q = 30 is an example value, not a measurement</sub>

### Solving for L

Set ω²LC = 1 and solve for L:

```math
L = \frac{1}{\omega^2 C} = \frac{1}{(2\pi f)^2\,C}
```

Unit check: 1 / ((rad/s)² · F) = s²/F. A farad is s/Ω and a henry is Ω·s, so s²/F = s²·Ω/s = Ω·s = H. The units come out in henries, as they should.

With the real numbers:

1. ω = 2πf = 2 × 3.14159 × 13.56 × 10⁶ = 8.520 × 10⁷ rad/s.
2. ω² = (8.520 × 10⁷)² = 7.259 × 10¹⁵ rad²/s².
3. ω²C = 7.259 × 10¹⁵ × 50 × 10⁻¹² = 3.630 × 10⁵.
4. L = 1 / (3.630 × 10⁵) = 2.755 × 10⁻⁶ H = **2.76 µH**.

### What is still an assumption here

- **That the chip's 50 pF is the only capacitance.** It isn't. The coil's turns, its pads and the back-layer bridge add a few picofarads in parallel. That amount can't be read from a datasheet, so it is measured on the real board in Step 6. This is why the coil is designed below 2.76 µH and topped up with a trim capacitor.
- **That the peak sits exactly at ω²LC = 1.** Strictly, the (ωRC)² term shifts the true peak very slightly. For any Q above about 10 the shift is under 0.5%, well inside what the trim capacitor corrects.

## Step 2: Choose the coil geometry

The coil is a 4-turn rectangular spiral, 80 × 48 mm on its outer edge, centred on the 85.6 × 54 mm card.

Inductance depends almost entirely on geometry. These are the knobs and why each is set where it is:

![The 4-turn coil fills the card, leaving a 71 x 39 mm window inside](img/03-coil-layout.png)

<sub>coil layout to scale · 80 × 48 mm, 4 turns, 0.8 mm trace, 0.4 mm gap</sub>

| Parameter | Symbol | Value | Why |
| --- | --- | --- | --- |
| Outer width | a₀ | 80 mm | As large as the card allows: more enclosed area catches more flux, which means more range. Leaves 2.8 mm to the card edge on each side. |
| Outer height | b₀ | 48 mm | Same reason; leaves 3 mm top and bottom. |
| Turns | N | 4 | Inductance grows roughly with N². Step 3 shows 4 is the only count that lands just under 2.76 µH. |
| Trace width | w | 0.8 mm | Wide enough for low resistance (Step 4), narrow enough to keep the coil area large. |
| Gap between turns | s | 0.4 mm | Far above JLCPCB's minimum. Wider gaps lower the turn-to-turn capacitance. |
| Pitch | p = w + s | 1.2 mm | Distance from one turn to the next. |
| Copper thickness | t | 18 µm (0.5 oz) | Flex board default. See the note in Step 4 for 1 oz. |

Each turn sits one pitch inside the last. Measured along the trace centreline, the four turns are:

| Turn | Width (mm) | Height (mm) | Length (mm) |
| --- | --- | --- | --- |
| 1 (outer) | 79.2 | 47.2 | 252.8 |
| 2 | 76.8 | 44.8 | 243.2 |
| 3 | 74.4 | 42.4 | 233.6 |
| 4 (inner) | 72.0 | 40.0 | 224.0 |
| Total |  |  | 953.6 |

The copper band is N·w + (N−1)·s = 3.2 + 1.2 = 4.4 mm wide, so the open window inside the coil is 71.2 × 39.2 mm. That window is where the chip, LED and capacitors can sit without sitting on top of a trace.

A spiral has one end outside and one end inside. To get the inner end back out to the chip, a short bridge runs on the back copper layer through two vias and crosses under the turns. That bridge is the only thing on the back layer near the coil.

## Step 3: Calculate the coil's inductance

Two independent methods put this coil at 2.38 and 2.47 µH, within 4% of each other and both safely under the 2.76 µH target.

### Method A: NXP's closed-form formula (by hand)

NXP's antenna design note AN11276 gives one formula for a rectangular planar coil. It averages the turns into one representative loop and scales by N to the power 1.8 (not 2, because the inner turns are smaller and don't fully link with the outer ones):

```math
L = \frac{\mu_0}{\pi}\left[x_1 + x_2 - x_3 + x_4\right] N^{1.8}
```

with

```math
\begin{aligned}
a_{avg} &= a_0 - N(w+s), \qquad b_{avg} = b_0 - N(w+s), \qquad d = \frac{2(t+w)}{\pi} \\
x_1 &= a_{avg}\,\ln\!\frac{2\,a_{avg} b_{avg}}{d\,\left(a_{avg}+\sqrt{a_{avg}^2+b_{avg}^2}\right)} \\
x_2 &= b_{avg}\,\ln\!\frac{2\,a_{avg} b_{avg}}{d\,\left(b_{avg}+\sqrt{a_{avg}^2+b_{avg}^2}\right)} \\
x_3 &= 2\left(a_{avg}+b_{avg}-\sqrt{a_{avg}^2+b_{avg}^2}\right), \qquad x_4 = \frac{a_{avg}+b_{avg}}{4}
\end{aligned}
```

Every length is in metres and μ₀/π = 4 × 10⁻⁷ H/m. The working below uses millimetres and converts at the end.

1. Average width: a\_avg = 80 − 4 × (0.8 + 0.4) = 80 − 4.8 = 75.2 mm.
2. Average height: b\_avg = 48 − 4.8 = 43.2 mm.
3. Equivalent wire diameter: d = 2 × (0.018 + 0.8) / π = 0.521 mm. This turns the flat trace into a round wire with about the same inductance.
4. Diagonal: √(75.2² + 43.2²) = √(5655.0 + 1866.2) = √7521.3 = 86.72 mm.
5. Shared numerator: 2 × 75.2 × 43.2 = 6497.3 mm².
6. x₁ = 75.2 × ln(6497.3 / (0.521 × (75.2 + 86.72))) = 75.2 × ln(6497.3 / 84.33) = 75.2 × ln(77.05) = 75.2 × 4.345 = 326.7 mm.
7. x₂ = 43.2 × ln(6497.3 / (0.521 × (43.2 + 86.72))) = 43.2 × ln(6497.3 / 67.66) = 43.2 × ln(96.03) = 43.2 × 4.565 = 197.2 mm.
8. x₃ = 2 × (75.2 + 43.2 − 86.72) = 2 × 31.68 = 63.4 mm.
9. x₄ = (75.2 + 43.2) / 4 = 29.6 mm.
10. Bracket: 326.7 + 197.2 − 63.4 + 29.6 = 490.1 mm = 0.4901 m.
11. Turns factor: 4^1.8 = 12.13.
12. L = 4 × 10⁻⁷ × 0.4901 × 12.13 = 2.38 × 10⁻⁶ H = **2.38 µH**.

### Method B: summing every segment (the calculator)

[`antenna_calc.py`](antenna_calc.py) takes a more exact route. It breaks the spiral into its 16 straight segments (4 sides × 4 turns) and adds up two kinds of term:

- **Self-inductance of each segment.** A flat bar of length l, width w and thickness t has L\_self = (μ₀ / 2π) · l · \[ln(2l / (w + t)) + 0.5 + (w + t) / 3l\]. The long 79 mm sides contribute much more than the short ones.
- **Mutual inductance between every pair of parallel segments.** Two parallel segments a distance d apart share flux. If their currents run the same way (the top sides of turns 1 and 2, say), the mutual term adds. If they run opposite ways (the top side against the bottom side), it subtracts. Perpendicular segments share no flux and are skipped.

The total is L = Σ L\_self + 2 Σ M (each pair counts twice, once from each side). For this coil that gives **2.47 µH**. Method B accounts for every turn's real position, so it is the one the design uses. Method A is a hand check that it is in the right range.

### Why 4 turns and not 3 or 5

The chart below runs both methods for 1 to 7 turns at the same outer size, trace and gap. 3 turns gives about 1.5 µH, far too low: the trim capacitor would have to be about 40 pF, and the coil would be very sensitive to it. 5 turns gives about 3.5 µH, above the target. A coil that is too large can't be fixed by adding capacitance, because capacitance only pulls the frequency down. 4 turns is the only count just under the line.

![Only 4 turns lands just under the 2.76 µH target](img/04-inductance-vs-turns.png)

<sub>antenna_calc.py and the AN11276 formula · 1 to 7 turns, same outer size</sub>

## Step 4: Check the resistance and Q

The coil's resistance is about 1.1 Ω at DC and 1.4 to 1.8 Ω at 13.56 MHz, which gives an unloaded Q of roughly 115 to 155.

Q (quality factor) compares the energy a coil stores to the energy it loses as heat each cycle. Higher Q means a taller, narrower resonance: more voltage for the chip from the same field, but less tolerance for being slightly off-frequency.

```math
Q = \frac{2\pi f L}{R}
```

1. DC resistance: R\_dc = ρ · l / (w · t), with copper resistivity ρ = 1.72 × 10⁻⁸ Ω·m. R\_dc = 1.72 × 10⁻⁸ × 0.9536 / (0.0008 × 0.000018) = 1.640 × 10⁻⁸ / 1.44 × 10⁻⁸ = **1.14 Ω**.
2. Skin depth at 13.56 MHz: δ = √(ρ / (π f μ₀)) = √(1.72 × 10⁻⁸ / (3.14159 × 13.56 × 10⁶ × 1.257 × 10⁻⁶)) = 17.9 µm. AC current crowds into roughly this depth from the surface.
3. Effect on 18 µm copper: the skin depth is about the same as the copper thickness, so the current can't spread evenly through the trace. It also crowds toward the trace edges. The AC resistance ends up about 1.2 to 1.6 times R\_dc, so R\_ac ≈ **1.4 to 1.8 Ω**. The calculator uses 1.2 × as its estimate.
4. Reactance: X\_L = 2πfL = 8.520 × 10⁷ × 2.47 × 10⁻⁶ = **210.5 Ω**.
5. Unloaded Q: 210.5 / 1.8 = 117 up to 210.5 / 1.37 = 154.

That is the coil on its own. Once the chip is powered, its internal resistance sits in parallel with the coil and drains energy, so the loaded Q drops a lot, typically into the tens. Loaded Q is what matters for data: the chip's reply sits on an 847 kHz subcarrier, and a resonance that is too narrow would cut off those sidebands. The NT3H2111 datasheet doesn't give one simple resistance number for this, so treat loaded Q as something to measure in Step 6 rather than calculate. A high unloaded Q is good news: it means the copper is wasting little, and the chip, not the trace, sets the final Q.

### If the board becomes 1 oz copper on rigid FR4

The planning thread is weighing two stacked 0.4 mm FR4 boards with 1 oz (35 µm) copper instead of the flex board. The same coil would change like this:

- **Resistance and Q go up modestly, not double.** R\_dc halves to 0.59 Ω, but at 13.56 MHz most of the current already flows in the outer 18 µm, so R\_ac only falls to roughly 1.1 to 1.3 Ω. Unloaded Q rises to about 160 to 190. Since the chip sets the loaded Q, the practical gain in range is small.
- **Inductance barely moves.** Thicker copper makes the equivalent wire slightly fatter (d goes from 0.521 to 0.532 mm), which lowers L by well under 1%.
- **Stray capacitance rises a little.** FR4 has a dielectric constant around 4.3 to 4.6, against about 3.3 to 3.5 for polyimide, and thicker copper puts more side wall facing the next turn. Both raise the turn-to-turn and pad capacitance. Expect the untrimmed resonance a little lower than on flex, so the trim capacitor would need a slightly smaller value.
- **Watch the second board.** Any copper fill or ground pour on the other board, sitting 0.4 mm under the coil, acts like a shorted turn. It would lower L and Q noticeably. Keep the area under the coil free of copper on both boards.

## Step 5: Tune it with a small capacitor

The 2.47 µH coil needs 55.8 pF in total, so about 5.8 pF must come from stray capacitance plus a trim capacitor.

1. Total capacitance for resonance with the real coil: C\_total = 1 / (ω²L) = 1 / (7.259 × 10¹⁵ × 2.47 × 10⁻⁶) = **55.8 pF**.
2. The chip supplies 50 pF, so 5.8 pF is missing.
3. With nothing added, the card would resonate at f₀ = 1 / (2π√(2.47 µH × 50 pF)) = **14.32 MHz**, about 6% high.
4. The coil, pads and bridge add an unknown few picofarads. If that is around 3 pF, the bare board lands near 13.9 MHz.
5. A 0402 C0G (NP0) capacitor across the antenna pins supplies the rest. C0G is used because its value barely changes with temperature or voltage.

The design aims high on purpose. Adding capacitance can only pull the frequency down; nothing you solder on can push it up. Starting a few hundred kHz above 13.56 MHz means one capacitor always fixes it.

![About 5.8 pF on top of the chip's 50 pF pulls the card down to 13.56 MHz](img/05-tuning-curve.png)

<sub>computed from f₀ = 1 / (2π√(LC)) · L = 2.47 µH, 50 pF chip, 0 to 10 pF added</sub>

The curve flattens slowly, so each extra picofarad moves the resonance by about 120 kHz near 13.56 MHz. That is why a 0402 capacitor in steps like 2.2, 2.7, 3.3 and 3.9 pF is fine enough for tuning.

### Picking the capacitor value from a measurement

Frequency goes as 1/√C, so to move from a measured frequency f\_meas down to 13.56 MHz, total capacitance must grow by the square of the ratio:

```math
C_{trim} = C_{now}\left[\left(\frac{f_{meas}}{13.56\ \text{MHz}}\right)^2 - 1\right]
```

Example: the bare board measures 13.91 MHz, which implies C\_now ≈ 53 pF (50 chip + 3 stray).

1. Ratio: 13.91 / 13.56 = 1.0258.
2. Squared: 1.0523.
3. C\_trim = 53 × 0.0523 = 2.77 pF.
4. Nearest standard value: 2.7 pF, which lands at about 13.57 MHz.

## Step 6: Measure the real board

The formulas get within about 5 to 10%, so the last step is always a measurement. A NanoVNA is enough.

1. **Make a pickup loop.** Wind one or two turns of wire about 2 to 3 cm across and solder it to an SMA connector on the NanoVNA's port 1. Calibrate the VNA (open, short, load) at the connector first.
2. **Sweep 10 to 20 MHz** and display S11 (or the impedance's real part).
3. **Measure the assembled card,** with the NT3H2111 soldered on and no trim capacitor yet. The chip's 50 pF is part of the resonance, so a bare coil would read far too high.
4. **Hold the loop a few millimetres above the card's coil.** The card's resonance shows up as a small dip or wiggle in the trace. The dip's frequency is f\_meas. Keep the loop loosely coupled: pushing it closer drags the reading.
5. **Work out the trim capacitor** with the Step 5 formula, fit it, and measure again. Aim for 13.56 MHz, within about ±100 kHz.
6. **Optional Q check.** The dip's width at its −3 dB points gives Q = f₀ / bandwidth. Read at low field strength, this is close to the loaded Q of the card.
7. **Final test with a phone.** Read the card with NXP TagInfo or NFC Tools from different angles and distances, and with the card inside a wallet.

To check the inductance by itself, measure the bare coil (no chip) directly across its pads at 1 MHz, well below its self-resonance: L = X / (2π × 1 MHz). It should read close to 2.47 µH.

## Summary of the numbers

| Quantity | Value | Where it comes from |
| --- | --- | --- |
| Operating frequency | 13.56 MHz | NFC standard |
| Chip input capacitance | 50 pF | NT3H2111 datasheet |
| Target inductance | 2.76 µH | Step 1 |
| Designed inductance | 2.47 µH (hand check 2.38 µH) | Step 3 |
| Trace length | 953.6 mm | Step 2 |
| Resistance, DC / 13.56 MHz | 1.14 Ω / 1.4 to 1.8 Ω | Step 4 |
| Unloaded Q | about 115 to 155 | Step 4 |
| Total capacitance needed | 55.8 pF | Step 5 |
| Resonance with 50 pF only | 14.32 MHz | Step 5 |
| Trim capacitor | about 3 to 6 pF, set by measurement | Steps 5 and 6 |

To try other sizes, change the outer size, trace width, gap or turns in [`antenna_calc.py`](antenna_calc.py) and rerun it. It prints L, resistance and Q for every combination.
