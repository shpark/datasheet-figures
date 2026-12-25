"""Build the offline gallery and the four examples shown in the README."""
import math
from html import escape
from layout import ROOT, axes, box, dot, ground, label, path, resistor, sample, timing, trace, vertical

html = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Datasheet Figures · Example library</title>
<link rel="stylesheet" href="fonts/open-sans.css">
<link rel="stylesheet" href="figures.css">
<link rel="stylesheet" href="gallery.css">
</head>
<body>
<header>ENGINEERING GRAPHICS &nbsp; / &nbsp; 01 <button hidden type="button">Dark theme</button></header>
<main>
<h1>Datasheet Figures</h1>
<p>Four ways to explain signal behavior with inline SVG. Each example uses illustrative values and works offline.</p>
"""


def figure(n, key, title, desc, frame, body, caption, cursor=False):
    global html
    drawing = sample(key, title, desc, frame, body)
    controls = ""
    if cursor:
        overlay = """<g data-ds-cursor="" data-ds-origin="120" data-ds-step="70" data-ds-unit="ns" transform="translate(400 0)">
<path d="M0 36V129"/><path class="ds-solid" d="M-5 32H5L0 40Z"/>
</g>"""
        drawing = drawing.replace("</svg>", overlay + "\n</svg>")
        controls = ('<div data-ds-controls hidden><label>Cursor<input type="range" min="0" max="9" '
                    'value="4"></label><output aria-live="polite">4 ns</output></div>\n')
    html += f"""<section>
<h2><span class="index">0{n}</span>{escape(title)}</h2>
<figure class="ds" style="--ds-width:{frame[2]}px">
<div class="ds-scroll" tabindex="0" role="region" aria-label="{escape(title)}">
{drawing}
</div>
{controls}<figcaption>{escape(caption)}</figcaption>
</figure>
</section>
"""


frame, wave = timing(9, [("REQ",0,[1,6]),("ACK",0,[4,8])], [1,4], [(1,4,"3 ns")])
figure(1, "request-acknowledge", "Request and acknowledge",
       "Request rises at 1 ns. Acknowledge rises at 4 ns. Request falls at 6 ns and acknowledge falls at 8 ns.",
       frame, wave, "ACK rises 3 ns after REQ. The dashed lines mark the midpoints of the rising edges.", cursor=True)

circuit = (dot(52,42,4,"") + path("M56 42H120 M168 42H326 M242 42V87 M226 87H258 M226 96H258 M242 96V137") +
           resistor(144,42) + dot(242,42) + ground(242,137) + dot(330,42,4,"") +
           label(144,21,"1 kΩ") + label(270,97,"2 nF","","start") +
           '<text x="10" y="47">V<tspan dy="4" class="ds-small">in</tspan></text>\n'
           '<text x="342" y="47">V<tspan dy="4" class="ds-small">out</tspan></text>\n')
figure(2, "rc", "A first-order low-pass filter",
       "A one kilohm resistor connects the input to the output. A two nanofarad capacitor connects the output to ground.",
       (0,0,386,156), circuit,
       "The resistor limits charging current. With an ideal source and no load, the time constant is 1 kΩ × 2 nF = 2 µs.")

# A one-volt step with a two-microsecond time constant.
charge = axes(78,10,582,234, [(78+49*i,i) for i in range(0,11,2)],
              [(234-210*v,f"{v:g}") for v in (0,.25,.5,.75,1)], "Time (µs)", "Output (V)")
points = [(78+2.45*i,234-210*(1-math.exp(-i/40))) for i in range(201)]
charge += trace(points)
for i in range(40,201,40):
    charge += dot(*points[i],4)
charge += path(f"M78 {points[40][1]:g}H176", "guide")
charge += label(191,points[40][1]+20,"0.632 V at 2 µs","note","start")
figure(3, "step", "Charging after a voltage step",
       "For an input step from zero to one volt, the output reaches 0.632 volts after 2 microseconds and 0.993 volts after 10 microseconds.",
       (0,0,593,291), charge,
       "The dots are one time constant apart. The dashed line marks the first sample. The curve follows 1 − exp(−t / 2 µs) for a 1 V step.")

rows = ["xxxxmmmxxxx","xxmmpppmmxx","xmpppppppmx","mpppppppppm",
        "xmpppppppmx","xxmmpppmmxx","xxxxmmmxxxx"]
grid = vertical(20,88,"Offset (mV)") + label(245,206,"Delay (taps)")
for j,row in enumerate(rows):
    y = 11+22*j
    grid += label(59,y+16,30-j*10,"num","end")
    for i,status in enumerate(row):
        x = 69+i*32
        if status == "p":
            grid += box(x,y,32,22,"shade")
        grid += box(x,y,32,22,"rule")
        grid += label(x+16,y+15,{"p":"P","m":"M","x":"F"}[status],"small")
        if i == 5 and j == 3:
            grid += dot(x+16,y+11,9,"")
for i in range(11):
    grid += label(85+i*32,184,i-5,"num")
for j, text in enumerate(["P   Pass","M  Marginal","F   Fail"]):
    grid += label(445,53+26*j,text,"","start")
grid += dot(449,135,9,"") + label(467,140,"Selected","","start")
figure(4, "sweep", "Timing and voltage sweep",
       "At zero offset, delays from minus four through plus four taps pass. At plus or minus 30 millivolts no delay passes. The selected point is zero taps and zero millivolts.",
       (0,0,568,218), grid, "The shaded cells pass. The ring marks the selected point. At zero offset, nine consecutive delay settings pass.")
html += """</main>
<footer><a href="README.md">AUTHOR GUIDE</a><span>MIT · V1</span></footer>
<script src="figures.js"></script>
<script>
const button = document.querySelector('button');
button.hidden = false;
button.onclick = () => {
  const root = document.documentElement;
  const dark = root.dataset.theme !== 'dark';
  root.dataset.theme = dark ? 'dark' : 'light';
  button.textContent = dark ? 'Light theme' : 'Dark theme';
};
DatasheetFigures.bindCursor(document.querySelector('figure'));
</script>
</body>
</html>
"""
(ROOT / "index.html").write_text(html, encoding="utf-8")
