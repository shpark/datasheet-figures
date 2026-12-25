"""Generate standalone technical illustrations and the samples catalogue."""
import math
from html import escape
from pathlib import Path

OUT = Path(__file__).with_name("samples")
OUT.mkdir(exist_ok=True)
catalog = {}

STYLE = """<style>
  svg { color: #17212c; background: #fff; fill: none; stroke: currentColor;
        stroke-width: 1.6; stroke-linejoin: round; }
  @media (prefers-color-scheme: dark) { svg { color: #edf3fb; background: #0d1117; } }
  @media print { svg { color: black; background: white; } }
  text { font: 14px system-ui, sans-serif; fill: currentColor; stroke: none; }
  .name { font-weight: 600; }
  .small { font-size: 12px; }
  .rule { stroke-width: 1; }
  .grid { stroke-width: 1; stroke-opacity: .28; }
  .guide { stroke-width: 1; stroke-dasharray: 4 4; }
  .second { stroke-dasharray: 7 4; }
  .dot { stroke: none; fill: currentColor; }
  .shade { fill: currentColor; fill-opacity: .12; }
</style>"""


def add(key, title):
    catalog.setdefault(section, []).append((key, title))


def save(key, title, desc, height, body):
    add(key, title)
    content = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1050" height="{1.5*height:g}" viewBox="0 0 700 {height}"
 role="img" aria-labelledby="{key}-title" aria-describedby="{key}-desc">
<title id="{key}-title">{escape(title)}</title>
<desc id="{key}-desc">{escape(desc)}</desc>
{STYLE}
{body.strip()}
</svg>
"""
    (OUT / (key + ".svg")).write_text(content, encoding="utf-8")


def label(x, y, s, cls="", anchor="middle"):
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" class="{cls}">{escape(str(s))}</text>\n'


def path(d, cls=""):
    return f'<path class="{cls}" d="{d}"/>\n'


def box(x, y, w, h, cls=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" class="{cls}"/>\n'


def dot(x, y, r=3, cls="dot"):
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r}" class="{cls}"/>\n'


def arrow(x, y, u, v):
    angle = math.degrees(math.atan2(v - y, u - x))
    return path(f"M{x} {y}L{u} {v}") + (
        f'<path class="dot" transform="translate({u} {v}) rotate({angle:g})" d="M0 0L-9 -4V4Z"/>\n')


def block(x, y, w, h, title, sub=""):
    cx, cy = x + w / 2, y + h / 2
    s = box(x, y, w, h) + label(cx, cy - 5 if sub else cy + 5, title, "name")
    return s + (label(cx, cy + 15, sub, "small") if sub else "")


def legend(s):
    return label(350, 24, s, "name")


section = "Digital timing"
add("request-acknowledge", "Request and acknowledge")


def timing(key, title, desc, traces, guides, note):
    # Each unit is 1 ns. Transition positions mark edge midpoints.
    bottom = 48 + len(traces) * 52
    s = legend(note)
    for t in guides:
        x = 130 + 44 * t
        s += path(f"M{x} 38V{bottom}", "guide")
    for i, (name, level, edges) in enumerate(traces):
        mid = 64 + i * 52
        y = mid + 14 - 28 * level
        d = f"M130 {y}"
        for t in edges:
            x = 130 + 44 * t
            y = 2 * mid - y
            d += f"H{x-3}L{x+3} {y}"
        s += label(110, mid+5, name, "name", "end") + path(d + "H658")
    s += path(f"M130 {bottom}H658", "rule")
    for i in range(13):
        x = 130 + 44*i
        s += path(f"M{x} {bottom-4}v8", "rule") + label(x, bottom+21, i, "small")
    s += label(394, bottom+44, "Time (ns)")
    save(key, title, desc, bottom+60, s)


clock = ("CLK", 0, list(range(1, 12)))
timing("divide-by-two", "Clock divider", "The output toggles on each rising clock edge. Its period is 4 ns.",
       [clock, ("DIV2", 0, [1,3,5,7,9,11])], [1,5,9], "One output cycle spans two input cycles")
timing("setup-hold", "Setup and hold margins", "Data is stable from 3 to 6 ns. The rising sampling edge occurs at 5 ns.",
       [("DATA", 0, [3,6]), ("CLK", 0, [5,9])], [3,5,6], "Data is stable 2 ns before and 1 ns after the rising edge")
timing("dead-time", "Non-overlapping enables", "Each driver turns off 1 ns before the other turns on.",
       [("DRIVE A", 1, [2,6,10]), ("DRIVE B", 0, [3,5,11])], [2,3,5,6,10,11], "Both drivers are off during each 1 ns gap")
timing("reset-release", "Synchronous reset release", "Active-low reset deasserts at 4 ns. The first stage rises at 5 ns and the second at 7 ns.",
       [clock, ("RESET_N", 0, [4]), ("STAGE 1", 0, [5]), ("STAGE 2", 0, [7])], [5,7], "Reset releases through two rising clock edges")
timing("ready-valid", "Ready and valid handshake", "Valid is high from 2 to 8 ns and ready from 6 to 10 ns. The transfer occurs at 7 ns.",
       [clock, ("VALID", 0, [2,8]), ("READY", 0, [6,10])], [7], "Both inputs are high at the 7 ns rising edge")
timing("pulse-filter", "Glitch rejection", "A 1 ns input pulse is rejected. A 5 ns pulse passes with a 2 ns delay on both edges.",
       [("INPUT", 0, [1,2,4,9]), ("OUTPUT", 0, [6,11])], [4,6,9,11], "Output changes after the input holds a new level for 2 ns")

section = "Circuit schematics"
add("rc", "RC low-pass filter")


def resistor(x, y, vertical=False):
    turn = " rotate(90)" if vertical else ""
    return f'<path transform="translate({x} {y}){turn}" d="M0 0L6 -10L18 10L30 -10L42 10L54 -10L66 10L72 0"/>\n'


def ground(x, y):
    return path(f"M{x-18} {y}h36m-29 7h22m-16 7h10")


def terminal(x, y, name, left=True):
    return dot(x, y, 4, "") + label(x-14 if left else x+14, y+5, name, "", "end" if left else "start")


save("divider", "Resistive divider", "Two equal 10 kΩ resistors divide an ideal 3 V input to 1.5 V with no load.", 220,
     legend("Equal resistances halve the unloaded voltage") +
     terminal(120, 72, "3 V") + path("M124 72H205 M277 72H548 M360 72V94 M360 166V185") +
     resistor(205,72) + resistor(360,94,True) + dot(360,72) + ground(360,185) +
     label(241,51,"10 kΩ") + label(407,135,"10 kΩ") + terminal(552,72,"1.5 V",False))
save("high-pass", "RC high-pass filter", "A 10 nF series capacitor feeds a 1 kΩ resistor to ground. The time constant is 10 µs.", 220,
     legend("The series capacitor blocks steady current") +
     terminal(108,76,"Input") + path("M112 76H233 M233 55V97 M244 55V97 M244 76H560 M402 76V95 M402 167V186") +
     label(239,45,"10 nF") + resistor(402,95,True) + dot(402,76) + ground(402,186) +
     label(443,135,"1 kΩ") + terminal(564,76,"Output",False))
save("pull-up", "Pull-up and switch", "A 4.7 kΩ resistor pulls the input to 3.3 V. Closing the switch grounds the input.", 242,
     legend("The open switch leaves the input high") +
     terminal(120,65,"3.3 V") + path("M124 65H203 M275 65H550 M368 65V113 M368 121L336 165 M368 179V206") +
     resistor(203,65) + label(239,44,"4.7 kΩ") + dot(368,65) + dot(368,117,4,"") + dot(368,175,4,"") +
     label(426,150,"Switch") + terminal(554,65,"Input",False) + ground(368,206))
save("termination", "Parallel termination", "A 50 Ω resistor terminates a 50 Ω line at the receiver.", 224,
     legend("The load resistance matches the line impedance") +
     block(35,50,110,60,"Driver") + block(544,50,121,60,"Receiver") +
     path("M145 80H202 M382 80H544 M466 80V100 M466 172V190") +
     '<rect x="202" y="65" width="180" height="30" rx="15"/>\n' + label(292,85,"50 Ω line") +
     dot(466,80) + resistor(466,100,True) + label(508,142,"50 Ω") + ground(466,190))
save("bypass", "Local decoupling", "A 100 nF capacitor and a 1 µF capacitor connect in parallel across the supply and return near the load.", 218,
     legend("Two parallel capacitors share the supply rails") +
     terminal(100,65,"Supply") + terminal(100,178,"Return") + path("M104 65H538 M104 178H538") +
     block(538,46,116,150,"Load") +
     ''.join(dot(x,65) + dot(x,178) + path(f"M{x} 65V115 M{x-17} 115h34 M{x-17} 126h34 M{x} 126V178") +
             label(x+59,125,name) for x,name in [(192,"1 µF"),(364,"100 nF")]))

section = "Response curves"
add("step", "RC step response")


def plot(key, title, desc, xlabel, ylabel, xticks, yticks, fn, points=None, marker=None):
    def px(x):
        return 92 + 548 * (x - xticks[0]) / (xticks[-1] - xticks[0])

    def py(y):
        return 232 - 174 * (y - yticks[0]) / (yticks[-1] - yticks[0])

    s = legend(title)
    for y in yticks:
        s += path(f"M92 {py(y)}H640", "grid") + label(80, py(y)+4, f"{y:g}", "small", "end")
    for x in xticks:
        s += path(f"M{px(x)} 232v5", "rule") + label(px(x), 255, f"{x:g}", "small")
    s += path("M92 52V232H645", "rule") + label(366, 279, xlabel)
    s += f'<text transform="translate(23 145) rotate(-90)" text-anchor="middle">{ylabel}</text>\n'
    if points is None:
        xs = [xticks[0] + (xticks[-1]-xticks[0])*i/240 for i in range(241)]
        points = [(x, fn(x)) for x in xs]
    coords = " ".join(f"{px(x):.2f},{py(y):.2f}" for x,y in points)
    s += f'<polyline points="{coords}"/>\n'
    if marker is not None:
        x, y = px(marker), py(fn(marker))
        s += path(f"M92 {y}H{x}V232", "guide") + dot(x,y,4)
    save(key, title, desc, 296, s)


plot("low-pass-gain", "First-order low-pass gain", "For a 1 kHz cutoff, the gain is 1 at DC and about 0.707 at 1 kHz.",
     "Frequency (kHz)", "Voltage gain (V/V)", [0,1,2,3,4,5], [0,.25,.5,.75,1],
     lambda f: 1/math.sqrt(1+f*f), marker=1)
plot("ringing", "Underdamped step response", "A damped oscillation peaks above 1.3 V before settling near 1 V.",
     "Time (ns)", "Voltage (V)", [0,2,4,6,8,10], [0,.5,1,1.5],
     lambda t: 1-math.exp(-.6*t)*(math.cos(2*t)+.3*math.sin(2*t)), marker=math.pi/2)
plot("clipping", "Amplifier saturation", "The output follows twice the input between minus and plus 0.5 V. It clips at minus and plus 1 V.",
     "Input (V)", "Output (V)", [-1,-.5,0,.5,1], [-1,-.5,0,.5,1],
     lambda v: min(1,max(-1,2*v)))
plot("dynamic-power", "Switching power at fixed activity and frequency", "Power scales with voltage squared. At 0.8 V, power is 64% of its value at 1 V.",
     "Supply voltage (V)", "Relative power (%)", [0,.2,.4,.6,.8,1], [0,25,50,75,100],
     lambda v: 100*v*v, marker=.8)
plot("quantization", "Three-bit converter", "Each code spans 0.125 V between 0 and 1 V. The highest code is 7.",
     "Input (V)", "Output code", [0,.25,.5,.75,1], list(range(8)), None,
     [(x/8,y) for y in range(8) for x in (y,y+1)])
plot("thermal-pulse", "Heating and cooling during a power pulse", "Temperature starts at 25 °C. Heating stops after 6 s at about 63 °C. The thermal time constant is 2 s.",
     "Time (s)", "Temperature (°C)", [0,2,4,6,8,10,12], [25,35,45,55,65],
     lambda t: 25+40*(1-math.exp(-min(6,t)/2))*math.exp(-max(0,t-6)/2), marker=6)

section = "Logic and registers"
save("multiplexer", "Two-input multiplexer", "Select 0 routes A to Y. Select 1 routes B to Y.", 240,
     legend("Select one of two inputs") +
     path("M262 48L412 85V145L262 182Z") + label(283,89,0) + label(283,150,1) +
     arrow(116,84,262,84) + arrow(116,145,262,145) + arrow(412,115,566,115) +
     arrow(337,204,337,164) + label(337,224,"Select") + label(96,89,"A") +
     label(96,150,"B") + label(586,120,"Y"))
save("half-adder", "Half adder", "A and B feed an XOR gate for sum and an AND gate for carry. Dots mark connections at branches.", 240,
     legend("One-bit addition without carry-in") +
     block(275,48,144,70,"XOR") + block(275,148,144,70,"AND") +
     label(67,74,"A") + label(67,102,"B") + arrow(85,69,275,69) + arrow(85,97,275,97) +
     dot(142,69) + dot(202,97) + path("M142 69V169 M202 97V197") +
     arrow(142,169,275,169) + arrow(202,197,275,197) + arrow(419,83,542,83) +
     arrow(419,183,542,183) + label(578,88,"Sum") + label(578,188,"Carry"))


def register(x, title):
    return (block(x,56,118,76,title) + path(f"M{x+17} 132l7 -10l7 10") +
            label(x+14,84,"D","small") + label(x+104,84,"Q","small"))


save("synchronizer", "Two-stage synchronizer", "Two flip-flops in the destination clock domain sample a single asynchronous level in sequence.", 208,
     legend("Two stages share the destination clock") +
     register(162,"Stage 1") + register(406,"Stage 2") + arrow(108,80,162,80) +
     arrow(280,80,406,80) + arrow(524,80,590,80) + label(62,85,"Async in") + label(636,85,"Sync out") +
     label(125,181,"Clock") + path("M154 176H430V132 M186 176V132") + dot(186,176))
save("shift-register", "Serial shift register", "On each rising edge the input bit advances one stage. Three rising edges move a new bit to the output.", 208,
     legend("One bit advances on each rising edge") +
     ''.join(register(x,f"Bit {i}") + arrow(x-60,80,x,80) for i,x in enumerate([114,292,470])) +
     arrow(588,80,644,80) + label(35,85,"In") + label(668,85,"Out") +
     label(70,181,"Clock") + path("M100 176H494V132 M138 176V132 M316 176V132") + dot(138,176) + dot(316,176))
save("toggle", "Toggle flip-flop", "An inverter feeds the complement of Q back to D. A rising clock edge toggles the stored bit.", 248,
     legend("Inverted feedback divides the clock frequency by two") +
     register(280,"D flip-flop") + arrow(398,80,565,80) + label(594,85,"Q") +
     dot(490,80) + path("M490 80V194H379 M379 173V215L337 194Z") + dot(332,194,5,"") +
     path("M327 194H196V80") + arrow(196,80,280,80) +
     arrow(244,154,304,154) + path("M304 154V132") + label(233,159,"CLK","small","end") +
     label(356,235,"Inverter","small"))
save("parity", "Even parity generator", "Two XOR gates combine three inputs. The parity bit is one when the three input bits contain an odd number of ones.", 210,
     legend("Adding the parity bit makes the total number of ones even") +
     label(66,74,"A") + label(66,106,"B") + label(66,158,"C") +
     block(155,52,122,66,"XOR") + block(392,95,122,78,"XOR") +
     arrow(86,69,155,69) + arrow(86,101,155,101) + path("M277 85H336V116") +
     arrow(336,116,392,116) + arrow(86,153,392,153) + arrow(514,134,590,134) + label(626,139,"Parity"))

section = "Architecture and control"
save("pipeline", "Four-stage instruction pipeline", "An instruction passes through fetch, decode, execute and writeback. Each stage takes one illustrative cycle.", 160,
     legend("Four cycles from fetch to writeback") +
     ''.join(block(23+174*i,56,132,74,name,f"Cycle {i+1}") +
             (arrow(155+174*i,93,197+174*i,93) if i<3 else "")
             for i,name in enumerate(["Fetch","Decode","Execute","Writeback"])))
save("arbitration", "Shared memory arbitration", "Requests from the CPU and DMA engine reach a shared arbiter. Only the granted request reaches memory.", 230,
     legend("Two requesters share a memory port") +
     block(34,49,124,56,"CPU") + block(34,150,124,56,"DMA") +
     block(278,78,132,98,"Arbiter") + block(523,96,142,62,"Memory") +
     path("M158 77H218V102 M158 178H218V152") +
     arrow(218,102,278,102) + arrow(218,152,278,152) + arrow(410,127,523,127))
save("fifo", "FIFO occupancy", "The first three slots hold A, B and C in read order. A is next to leave and slot 3 is next to be written.", 190,
     legend("Three of eight FIFO slots are occupied") +
     ''.join(box(102+62*i,75,62,50,"shade" if i<3 else "") + label(133+62*i,145,i,"small") +
             (label(133+62*i,105,"ABC"[i],"name") if i<3 else "") for i in range(8)) +
     label(133,48,"Read next") + arrow(133,54,133,75) + label(319,48,"Write next") + arrow(319,54,319,75) +
     label(350,174,"Slot index"))
save("address", "Byte address fields", "An illustrative 16-bit address uses bits 15 to 10 for row, bits 9 and 8 for bank, bits 7 to 2 for column and bits 1 and 0 for byte.", 160,
     legend("One possible 16-bit byte address mapping") +
     ''.join(box(46+38*i,75,38*n,53) + label(46+38*i+19*n,106,name,"name")
             for i,n,name in [(0,6,"Row"),(6,2,"Bank"),(8,6,"Column"),(14,2,"Byte")]) +
     ''.join(label(65+38*i,61,15-i,"small") + path(f"M{46+38*i} 69v6","rule") for i in range(16)))
save("state-machine", "Three-state controller", "Start moves idle to busy. Completion moves busy to done. Acknowledge returns done to idle.", 200,
     legend("One operation per request") +
     block(43,75,125,60,"Idle") + block(286,75,125,60,"Busy") + block(529,75,125,60,"Done") +
     arrow(168,105,286,105) + arrow(411,105,529,105) + label(227,91,"Start") + label(470,91,"Complete") +
     path("M591 135V178H105") + arrow(105,178,105,135) + label(350,167,"Acknowledge"))
save("clock-tree", "Clock distribution", "A source fans out through two buffers to four sinks. Each path crosses one buffer.", 280,
     legend("Balanced clock tree with four sinks") +
     block(40,120,112,60,"Source") + path("M152 150H212 M212 86V214") + dot(212,150) +
     ''.join(arrow(212,y,274,y) + block(274,y-22,120,44,"Buffer") +
             path(f"M394 {y}H460 M460 {y-30}v60") + dot(460,y) for y in [86,214]) +
     ''.join(arrow(460,y,528,y) + block(528,y-19,121,38,f"Sink {i+1}") for i,y in enumerate([56,116,184,244])))
save("feedback-loop", "Temperature feedback", "A sensor reports temperature to the controller. The controller adjusts a fan that cools the device.", 216,
     legend("Temperature controls fan speed") +
     block(46,56,146,64,"Controller") + block(278,56,140,64,"Fan") + block(506,56,142,64,"Device") +
     arrow(192,88,278,88) + arrow(418,88,506,88) + label(235,75,"Speed","small") +
     label(462,75,"Airflow","small") + block(278,144,140,54,"Sensor") +
     path("M577 120V171 M278 171H119") + arrow(577,171,418,171) + arrow(119,171,119,120) +
     label(198,159,"Temperature","small"))

section = "Validation and characterization"
add("sweep", "Timing and voltage sweep")

plot("voltage-floor", "Minimum supply voltage", "The modeled minimum is 0.65 V through 1.2 GHz, then rises by 0.25 V per GHz to 0.85 V at 2 GHz.",
     "Frequency (GHz)", "Minimum supply (V)", [0,.4,.8,1.2,1.6,2], [.6,.65,.7,.75,.8,.85,.9],
     lambda f: max(.65,.65+.25*(f-1.2)), marker=1.2)
plot("bathtub", "Error probability across a bit period", "The illustrative error probability falls toward the center of a 100 ps bit period. The vertical scale shows its base-ten logarithm.",
     "Sampling time (ps)", "log₁₀(error probability)", [0,20,40,60,80,100], [-15,-12,-9,-6,-3,0],
     lambda t: math.log10(.5*math.erfc(min(t,100-t)/(6.7*math.sqrt(2)))))

eye = legend("One bit period with an illustrative receiver mask")
eye += path("M90 58V233H610 M350 53V238", "grid")
eye += path("M90 145H610", "guide")
for jitter, swing in [(-12,69),(0,80),(12,75)]:
    for sign in [-1,1]:
        coords = []
        for t in range(-15,116):
            v = math.tanh((t-jitter/4)/6)*math.tanh((100-t+jitter/4)/6)
            coords.append(f"{150+4*t},{145+sign*swing*v:.2f}")
        eye += '<polyline class="rule" points="'+' '.join(coords)+'"/>\n'
eye += path("M225 145L265 105H435L475 145L435 185H265Z","shade")
eye += dot(350,145,4) + label(350,129,"Sample","small")
eye += label(350,174,"Mask","small") + label(350,277,"Time (ps)")
eye += ''.join(label(150+4*t,253,t,"small") for t in [0,25,50,75,100])
eye += '<text transform="translate(48 145) rotate(-90)" text-anchor="middle">Relative voltage</text>'
save("eye", "Eye diagram", "Six idealized transitions bound an opening centered at 50 ps. The shaded hexagon is a mask and the dot is the sampling point.", 296, eye)

hist = legend("Illustrative delays grouped into 5 ps bins")
counts = [1,3,8,15,20,10,5,2]
for i,count in enumerate(counts):
    x = 115 + 60*i
    hist += box(x,232-8*count,60,8*count,"shade") + label(x+30,225-8*count,count)
hist += path("M115 52V232H595","rule")
hist += ''.join(label(115+60*i,252,80+5*i,"small") for i in range(9))
hist += label(355,277,"Delay (ps)") + '<text transform="translate(75 142) rotate(-90)" text-anchor="middle">Count</text>'
save("delay-histogram", "Delay histogram", "Of 64 illustrative delay samples, 20 fall between 100 ps inclusive and 105 ps exclusive. This is the largest bin.", 296, hist)

wafer = dot(265,169,131,"") + label(492,93,"Wafer test","name")
wafer += box(431,122,20,20) + label(467,137,"Pass","","start")
wafer += box(431,162,20,20) + path("M435 166l12 12m0 -12l-12 12") + label(467,177,"Fail","","start")
failed = {(-4,0),(-4,1),(-3,2),(-3,3),(-2,3),(2,-2)}
for row in range(-4,5):
    for col in range(-4,5):
        if (abs(row)+.5)**2+(abs(col)+.5)**2 > 26:
            continue
        x,y = 265+25*col,169+25*row
        wafer += box(x-11,y-11,22,22,"rule")
        if (col,row) in failed:
            wafer += path(f"M{x-6} {y-6}l12 12m0 -12l-12 12")
wafer += label(513,227,"Five failures cluster","small") + label(513,246,"near the lower left.","small")
save("wafer", "Wafer test map", "Crosses mark six failed dice. Five form a cluster near the lower left and one lies in the upper right.", 334, wafer)

search = legend("Find the first passing delay tap")
for row,(low, high, probe) in enumerate([(0,15,7),(8,15,11),(8,10,9),(10,10,10)]):
    y = 74+43*row
    search += label(77,y+20,f"Test {row+1}")
    for i in range(16):
        x = 122+29*i
        if row == 0:
            search += label(x+14,y-11,i,"small")
        search += box(x,y,28,30,"shade" if low <= i <= high else "grid")
        if probe == i:
            search += label(x+14,y+20,"×" if i<10 else "✓","name")
    search += label(626,y+20,"Fail" if probe<10 else "Pass")
search += label(350,264,"Shading marks the search interval before each test.","small")
save("binary-search", "Binary search for a delay threshold", "Taps 7 and 9 fail. Taps 11 and 10 pass. Assuming a monotone response, tap 10 is the first passing tap.", 286, search)

index = ["# Diagram samples", "", "Each drawing is available as an editable SVG and a high-resolution PNG. All values and scenarios are illustrative. The SVGs follow the viewer’s color scheme. PNGs use dark ink on white.", ""]
for group, entries in catalog.items():
    index += [f"## {group}", "", "| Diagram | Vector | Raster |", "| --- | --- | --- |"]
    for key, title in entries:
        index.append(f"| {title} | [SVG]({key}.svg) | [PNG]({key}.png) |")
    index.append("")
(OUT / "README.md").write_text("\n".join(index), encoding="utf-8")
