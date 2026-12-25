"""Generate the remaining 36 illustrations and index the complete sample set."""
import math

from layout import (OUT, arrow, axes, box, dot, ground, head, label, path,
                    resistor, sample, span, timing, trace, vertical)

catalog = {}


def add(key, title):
    catalog.setdefault(section, []).append((key, title))


def save(key, title, desc, frame, body):
    add(key, title)
    sample(key, title, desc, frame, body)


def block(x, y, w, h, title, sub=""):
    cx, cy = x+w/2, y+h/2
    text = label(cx,cy-5 if sub else cy+5,title,"label")
    if sub:
        text += label(cx,cy+16,sub)
    return box(x,y,w,h) + text


section = "Digital timing"
add("request-acknowledge", "Request and acknowledge")


def waveform(key, title, desc, traces, guides, spans=()):
    frame, drawing = timing(12,traces,guides,spans)
    save(key,title,desc,frame,drawing)


clock = ("CLK", 0, list(range(1, 12)))
waveform("divide-by-two", "Clock divider", "The output toggles on each rising clock edge. Its period is 4 ns.",
       [clock, ("DIV2", 0, [1,3,5,7,9,11])], [1,5,9], [(1,5,"4 ns"),(5,9,"4 ns")])
waveform("setup-hold", "Setup and hold margins", "Data is stable from 3 to 6 ns. The rising sampling edge occurs at 5 ns.",
       [("DATA", 0, [3,6]), ("CLK", 0, [5,9])], [3,5,6], [(3,5,"2 ns"),(5,6,"1 ns")])
waveform("dead-time", "Non-overlapping enables", "Each driver turns off 1 ns before the other turns on.",
       [("DRIVE A", 1, [2,6,10]), ("DRIVE B", 0, [3,5,11])], [2,3,5,6,10,11])
waveform("reset-release", "Synchronous reset release", "Active-low reset deasserts at 4 ns. The first stage rises at 5 ns and the second at 7 ns.",
       [clock, ("RESET_N", 0, [4]), ("STAGE 1", 0, [5]), ("STAGE 2", 0, [7])], [5,7])
waveform("ready-valid", "Ready and valid handshake", "Valid is high from 2 to 8 ns and ready from 6 to 10 ns. The transfer occurs at 7 ns.",
       [clock, ("VALID", 0, [2,8]), ("READY", 0, [6,10])], [7])
waveform("pulse-filter", "Glitch rejection", "A 1 ns input pulse is rejected. A 5 ns pulse passes with a 2 ns delay on both edges.",
       [("INPUT", 0, [1,2,4,9]), ("OUTPUT", 0, [6,11])], [4,6,9,11], [(4,6,"2 ns"),(9,11,"2 ns")])

section = "Circuit schematics"
add("rc", "RC low-pass filter")


def terminal(x, y, name, left=True):
    return dot(x,y,4,"") + label(x-14 if left else x+14,y+5,name,"","end" if left else "start")


save("divider", "Resistive divider", "Two equal 10 kΩ resistors divide an ideal 3 V input to 1.5 V with no load.",
     (0,0,183,249), label(68,20,"3 V") + path("M68 30V50 M68 98V146 M68 194V230 M68 122H115") +
     resistor(68,74,True) + resistor(68,170,True) + dot(68,122) + ground(68,230) +
     label(32,79,"10 kΩ") + label(32,175,"10 kΩ") + terminal(119,122,"1.5 V",False))
save("high-pass", "RC high-pass filter", "A 10 nF series capacitor feeds a 1 kΩ resistor to ground. The time constant is 10 µs.",
     (0,0,380,176), terminal(64,42,"Input") + path("M68 42H134 M134 26V58 M143 26V58 M143 42H294 M222 42V74 M222 122V157") +
     label(139,18,"10 nF") + resistor(222,98,True) + dot(222,42) + ground(222,157) +
     label(260,103,"1 kΩ") + terminal(298,42,"Output",False))
save("pull-up", "Pull-up and switch", "A 4.7 kΩ resistor pulls the input to 3.3 V. Closing the switch grounds the input.",
     (0,0,235,242), label(76,20,"3.3 V") + path("M76 30V47 M76 95V133 M76 141L47 180 M76 195V221 M76 114H165") +
     resistor(76,71,True) + label(36,76,"4.7 kΩ") + dot(76,114) + dot(76,137,4,"") + dot(76,191,4,"") +
     label(118,170,"Switch") + terminal(169,114,"Input",False) + ground(76,221))

# Each row has a different driver. Both lines have 50 ohm characteristic impedance.
termination = ""
for y, name in [(54,"Series"),(164,"Parallel")]:
    termination += label(11,y+5,name,"","start")
    termination += path(f"M94 {y-20}v40l34 -20Z M577 {y-20}v40l34 -20Z")
    termination += f'<rect x="280" y="{y-12}" width="180" height="24" rx="12"/>\n'
    termination += label(370,y+5,"50 Ω line") + path(f"M460 {y}H577")
    termination += label(593,y-29,"Receiver")
termination += (path("M128 54H182 M230 54H280 M128 164H280 M514 164V184 M514 232V249") +
                resistor(206,54) + label(206,33,"35 Ω") + label(114,92,"15 Ω driver") +
                label(114,202,"Low-Z driver") + dot(514,164) + resistor(514,208,True) +
                ground(514,249) + label(557,213,"50 Ω"))
save("termination","Line termination",
     "Top, 15 Ω of driver resistance plus a 35 Ω series resistor match the line. Bottom, a 50 Ω load terminates the receiver end.",
     (0,0,657,268),termination)
save("bypass", "Local decoupling", "A 100 nF capacitor and a 1 µF capacitor connect in parallel across the supply and return near the load.",
     (0,0,480,164), terminal(75,32,"Supply") + terminal(75,132,"Return") + path("M79 32H370 M79 132H370") +
     block(370,10,100,144,"Load") +
     ''.join(dot(x,32) + dot(x,132) + path(f"M{x} 32V78 M{x-16} 78h32 M{x-16} 87h32 M{x} 87V132") +
             label(x+51,87,name) for x,name in [(128,"1 µF"),(253,"100 nF")]))

section = "Response curves"
add("step", "RC step response")


def plot(key, title, desc, xlabel, ylabel, xticks, yticks, fn, points=None, marker=None):
    w,h = {"voltage-floor":(590,316), "bathtub":(591,286), "thermal-pulse":(672,294),
           "ringing":(558,286), "quantization":(478,356)}.get(key, (588,296))
    left, top, right, bottom = 73, 10, w-11, h-57

    def px(x):
        return left+9+(right-left-21)*(x-xticks[0])/(xticks[-1]-xticks[0])

    def py(y):
        return bottom-8-(bottom-top-20)*(y-yticks[0])/(yticks[-1]-yticks[0])

    def fmt(v):
        if key == "bathtub":
            return "10"+str(v).translate(str.maketrans("-0123456789","⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
        if key == "voltage-floor":
            return f"{v:.2f}"
        return f"{v:g}"

    if points is None:
        xs = [xticks[0]+(xticks[-1]-xticks[0])*i/240 for i in range(241)]
        points = [(x,fn(x)) for x in xs]
    curve = [(px(x),py(y)) for x,y in points]
    s = ""
    if key == "voltage-floor":
        s += path(f"M{px(0)} {top}V{py(.65)}H{px(1.2)}L{px(2)} {py(.85)}V{top}Z", "shade")
    s += axes(left,top,right,bottom,[(px(x),f"{x:g}") for x in xticks],
              [(py(y),fmt(y)) for y in yticks],xlabel,ylabel)
    s += trace(curve)
    if key == "voltage-floor":
        s += ''.join(dot(px(x),py(fn(x)),4) for x in xticks)
        s += label(px(.7),py(.81),"Pass","note") + label(px(1.75),py(.7),"Fail","note")
        s += label(px(.45),py(.65)+22,"0.65 V floor","note")
        s += label(px(1.2)-8,py(.65)-15,"Knee at 1.2 GHz","note","end")
    elif key == "bathtub":
        for exponent in (-3,-9):
            lo,hi = 0,50
            for _ in range(40):
                mid = (lo+hi)/2
                if fn(mid) > exponent:
                    lo = mid
                else:
                    hi = mid
            s += span(px(mid),px(100-mid),py(exponent),f"{100-2*mid:.1f} ps",True)
    elif marker is not None:
        x,y = px(marker),py(fn(marker))
        s += path(f"M{left} {y:g}H{x:g}V{bottom}", "guide") + dot(x,y,4)
        if key == "thermal-pulse":
            s += label(x+13,y+7,"Power off at 6 s","note","start")
            package = [(px(t),py(25+20*(1-math.exp(-min(6,t)/4))*math.exp(-max(0,t-6)/4))) for t in xs]
            s += trace(package,"second")
            s += label(px(1.4),py(53),"Die","note") + label(px(3),py(31),"Package","note")
            s += label(px(9.5),py(45),"Cooling","note")
        elif key == "dynamic-power":
            s += label(x-12,y-12,"64% at 0.8 V","note","end")
        elif key == "low-pass-gain":
            s += label(x+14,y-8,"0.707 at 1 kHz","note","start")
        elif key == "ringing":
            s += label(x+31,y+2,"First peak","note","start")
    save(key,title,desc,(0,0,w,h),s)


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
plot("thermal-pulse", "Heating and cooling during a power pulse", "Both sensors start at 25 °C. At power-off after 6 s, the die reaches 63 °C and the package 40.5 °C. The solid die trace has a 2 s time constant and the dashed package trace 4 s.",
     "Time (s)", "Temperature (°C)", [0,2,4,6,8,10,12], [25,35,45,55,65],
     lambda t: 25+40*(1-math.exp(-min(6,t)/2))*math.exp(-max(0,t-6)/2), marker=6)

section = "Logic and registers"
save("multiplexer", "Two-input multiplexer", "Select 0 routes A to Y. Select 1 routes B to Y.", (78, 38, 526, 200),
     path("M262 48L412 85V145L262 182Z") + label(283,89,0) + label(283,150,1) +
     arrow(116,84,262,84) + arrow(116,145,262,145) + arrow(412,115,566,115) +
     arrow(337,204,337,164) + label(337,224,"Select") + label(96,89,"A") +
     label(96,150,"B") + label(586,120,"Y"))
save("half-adder", "Half adder", "A and B feed an XOR gate for sum and an AND gate for carry. Dots mark connections at branches.", (48, 39, 565, 188),
     block(275,48,144,70,"XOR") + block(275,148,144,70,"AND") +
     label(67,74,"A") + label(67,102,"B") + arrow(85,69,275,69) + arrow(85,97,275,97) +
     dot(142,69) + dot(202,97) + path("M142 69V169 M202 97V197") +
     arrow(142,169,275,169) + arrow(202,197,275,197) + arrow(419,83,542,83) +
     arrow(419,183,542,183) + label(578,88,"Sum") + label(578,188,"Carry"))


def register(x, title):
    return (block(x,56,118,76,title) + path(f"M{x+17} 132l7 -10l7 10") +
            label(x+14,84,"D","num") + label(x+104,84,"Q","num"))


save("synchronizer", "Two-stage synchronizer", "Two flip-flops in the destination clock domain sample a single asynchronous level in sequence.", (18, 46, 665, 147),
     register(162,"Stage 1") + register(406,"Stage 2") + arrow(108,80,162,80) +
     arrow(280,80,406,80) + arrow(524,80,590,80) + label(62,85,"Async in") + label(636,85,"Sync out") +
     label(125,181,"Clock") + path("M154 176H430V132 M186 176V132") + dot(186,176))
save("shift-register", "Serial shift register", "On each rising edge the input bit advances one stage. Three rising edges move a new bit to the output.", (12, 46, 679, 147),
     ''.join(register(x,f"Bit {i}") + arrow(x-60,80,x,80) for i,x in enumerate([114,292,470])) +
     arrow(588,80,644,80) + label(35,85,"In") + label(668,85,"Out") +
     label(70,181,"Clock") + path("M100 176H494V132 M138 176V132 M316 176V132") + dot(138,176) + dot(316,176))
save("toggle", "Toggle flip-flop", "An inverter feeds the complement of Q back to D. A rising clock edge toggles the stored bit.", (186, 47, 431, 200),
     register(280,"D flip-flop") + arrow(398,80,565,80) + label(594,85,"Q") +
     dot(490,80) + path("M490 80V194H379 M379 173V215L337 194Z") + dot(332,194,5,"") +
     path("M327 194H196V80") + arrow(196,80,280,80) +
     path("M244 154H304") + arrow(304,154,304,132) + label(233,159,"CLK","num","end") +
     label(356,235,"Inverter","num"))
save("parity", "Even parity generator", "Two XOR gates combine three inputs. The parity bit is one when the three input bits contain an odd number of ones.", (48, 43, 616, 140),
     label(66,74,"A") + label(66,106,"B") + label(66,158,"C") +
     block(155,52,122,66,"XOR") + block(392,95,122,78,"XOR") +
     arrow(86,69,155,69) + arrow(86,101,155,101) + path("M277 85H336V116") +
     arrow(336,116,392,116) + arrow(86,153,392,153) + arrow(514,134,590,134) + label(626,139,"Parity"))

section = "Architecture and control"
save("pipeline", "Four-stage instruction pipeline", "An instruction passes through fetch, decode, execute and writeback. Each stage takes one illustrative cycle.", (14, 47, 672, 92),
     ''.join(block(23+174*i,56,132,74,name,f"Cycle {i+1}") +
             (arrow(155+174*i,93,197+174*i,93) if i<3 else "")
             for i,name in enumerate(["Fetch","Decode","Execute","Writeback"])))
save("arbitration", "Shared memory arbitration", "Requests from the CPU and DMA engine reach a shared arbiter. Only the granted request reaches memory.", (25, 40, 649, 175),
     block(34,49,124,56,"CPU") + block(34,150,124,56,"DMA") +
     block(278,78,132,98,"Arbiter") + block(523,96,142,62,"Memory") +
     path("M158 77H218V102 M158 178H218V152") +
     arrow(218,102,278,102) + arrow(218,152,278,152) + arrow(410,127,523,127))
save("fifo", "FIFO occupancy", "The first three slots hold A, B and C in read order. A is next to leave and slot 3 is next to be written.", (83, 27, 525, 159),
     ''.join(box(102+62*i,75,62,50) + (box(102+62*i,75,62,50,"shade") if i<3 else "") + label(133+62*i,145,i,"num") +
             (label(133+62*i,105,"ABC"[i],"label") if i<3 else "") for i in range(8)) +
     label(133,48,"Read next") + arrow(133,54,133,75) + label(319,48,"Write next") + arrow(319,54,319,75) +
     label(350,174,"Slot index"))
save("address", "Byte address fields", "An illustrative 16-bit address uses bits 15 to 10 for row, bits 9 and 8 for bank, bits 7 to 2 for column and bits 1 and 0 for byte.", (37, 40, 626, 97),
     ''.join(box(46+38*i,75,38*n,53) + label(46+38*i+19*n,106,name,"label")
             for i,n,name in [(0,6,"Row"),(6,2,"Bank"),(8,6,"Column"),(14,2,"Byte")]) +
     ''.join(label(65+38*i,61,15-i,"num") + path(f"M{46+38*i} 69v6","rule") for i in range(16)))
save("state-machine", "Three-state controller", "Start moves idle to busy. Completion moves busy to done. Acknowledge returns done to idle.", (30, 33, 638, 160),
     ''.join(dot(x,86,36,"") + label(x,91,name,"label") for x,name in [(88,"Idle"),(349,"Busy"),(610,"Done")]) +
     arrow(124,86,313,86) + arrow(385,86,574,86) + label(219,73,"Start") + label(480,73,"Complete") +
     path("M610 122V178H88") + arrow(88,178,88,122) + label(350,167,"Acknowledge"))
save("clock-tree", "Clock distribution", "A source fans out through two buffers to four sinks. Each path crosses one buffer.", (31, 28, 627, 244),
     block(40,120,112,60,"Source") + path("M152 150H212 M212 86V214") + dot(212,150) +
     ''.join(arrow(212,y,274,y) + block(274,y-22,120,44,"Buffer") +
             path(f"M394 {y}H460 M460 {y-30}v60") + dot(460,y) for y in [86,214]) +
     ''.join(arrow(460,y,528,y) + block(528,y-19,121,38,f"Sink {i+1}") for i,y in enumerate([56,116,184,244])))
save("feedback-loop", "Temperature feedback", "A sensor reports temperature to the controller. The controller adjusts a fan that cools the device.", (37, 47, 620, 160),
     block(46,56,146,64,"Controller") + block(278,56,140,64,"Fan") + block(506,56,142,64,"Device") +
     arrow(192,88,278,88) + arrow(418,88,506,88) + label(235,75,"Speed","num") +
     label(462,75,"Airflow","num") + block(278,144,140,54,"Sensor") +
     path("M577 120V171 M278 171H119") + arrow(577,171,418,171) + arrow(119,171,119,120) +
     label(198,159,"Temperature","num"))

section = "Validation and characterization"
add("sweep", "Timing and voltage sweep")

plot("voltage-floor", "Minimum supply voltage", "The modeled minimum is 0.65 V through 1.2 GHz, then rises by 0.25 V per GHz to 0.85 V at 2 GHz. The shaded area passes.",
     "Frequency (GHz)", "Minimum supply (V)", [0,.4,.8,1.2,1.6,2], [.6,.65,.7,.75,.8,.85,.9],
     lambda f: max(.65,.65+.25*(f-1.2)), marker=1.2)
plot("bathtub", "Error probability across a bit period", "The illustrative error probability falls toward the center of a 100 ps bit period. Arrows mark the opening at error probabilities of 10⁻³ and 10⁻⁹.",
     "Sampling time (ps)", "Error probability", [0,20,40,60,80,100], [-15,-12,-9,-6,-3,0],
     lambda t: math.log10(.5*math.erfc(min(t,100-t)/(6.7*math.sqrt(2)))))

eye = axes(73,12,591,230, [(132+4*t,t) for t in (0,25,50,75,100)],
           [(201,"0"),(41,"1")],"Time (ps)","Relative voltage")
for jitter,swing in [(-3,69),(0,80),(3,75)]:
    for sign in [-1,1]:
        def level(t):
            return math.tanh((t-jitter)/6)*math.tanh((100-t+jitter)/6)
        eye += trace([(132+4*t,121+sign*swing*level(t)) for t in range(-14,115)])
mask = "M207 121L247 81H417L457 121L417 161H247Z"
eye += path(mask,"shade") + path(mask,"rule") + dot(332,121,4) + label(332,103,"Mask")
eye += path("M207 127V223 M457 127V223 M338 52H610 M338 190H610","guide")
eye += span(207,457,217,"Mask width",True)
eye += path("M602 52V190","rule") + head(602,52,-90) + head(602,190,90)
eye += label(642,114,"Eye") + label(642,138,"height")
save("eye", "Eye diagram", "Six idealized transitions bound an opening centered at 50 ps. The shaded hexagon is a mask and the dot is the sampling point. Arrows show mask width and eye height.",
     (0,0,685,287),eye)

hist = ""
counts = [1,3,8,15,20,10,5,2]
for i,count in enumerate(counts):
    x = 115 + 60*i
    hist += box(x,232-8*count,60,8*count,"shade") + box(x,232-8*count,60,8*count,"rule") + label(x+30,225-8*count,count)
hist += path("M115 52V232H595")
hist += ''.join(label(115+60*i,252,80+5*i,"num") for i in range(9))
hist += label(355,277,"Delay (ps)") + '<text transform="translate(75 142) rotate(-90)" text-anchor="middle">Count</text>'
save("delay-histogram", "Delay histogram", "Of 64 illustrative delay samples, 20 fall between 100 ps inclusive and 105 ps exclusive. This is the largest bin.", (51,39,566,251), hist)

wafer = dot(265,169,131,"") + label(492,93,"Wafer test")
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
wafer += label(513,224,"Five failures cluster","num") + label(513,248,"near the lower left.","num")
save("wafer", "Wafer test map", "Crosses mark six failed dice. Five form a cluster near the lower left and one lies in the upper right.", (124,29,466,280), wafer)

search = ""
for row,(low, high, probe) in enumerate([(0,15,7),(8,15,11),(8,10,9),(10,10,10)]):
    y = 74+43*row
    search += label(77,y+20,f"Test {row+1}")
    for i in range(16):
        x = 122+29*i
        if row == 0:
            search += label(x+14,y-11,i,"num")
        search += box(x,y,28,30,"grid")
        if low <= i <= high:
            search += box(x,y,28,30,"shade")
        if probe == i:
            search += label(x+14,y+20,"×" if i<10 else "✓","label")
    search += label(626,y+20,"Fail" if probe<10 else "Pass")
search += label(350,264,"Shading marks the search interval before each test.","num")
save("binary-search", "Binary search for a delay threshold", "Taps 7 and 9 fail. Taps 11 and 10 pass. Assuming a monotone response, tap 10 is the first passing tap.", (46,40,613,238), search)

index = ["# Diagram samples", "", "Each drawing is available as an editable SVG and a high-resolution PNG. All values and scenarios are illustrative. Each SVG uses its natural dimensions and embeds Open Sans. PNGs are 2100 pixels wide with black ink on white.", ""]
for group, entries in catalog.items():
    index += [f"## {group}", "", "| Diagram | Vector | Raster |", "| --- | --- | --- |"]
    for key, title in entries:
        index.append(f"| {title} | [SVG]({key}.svg) | [PNG]({key}.png) |")
    index.append("")
(OUT / "README.md").write_text("\n".join(index), encoding="utf-8")
