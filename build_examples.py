from pathlib import Path
html = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Datasheet Figures · Example library</title>
<link rel="stylesheet" href="figures.css">
<link rel="stylesheet" href="gallery.css">
</head>
<body>
<header>ENGINEERING GRAPHICS &nbsp; / &nbsp; 01 <button hidden type="button">Dark theme</button></header>
<main>
<h1>Datasheet Figures</h1>
<p>Four ways to explain signal behavior with inline SVG. Each example uses illustrative values and works offline.</p>
"""
def text(x,y,s,cls='',anchor='middle'):
 return f'<text x="{x}" y="{y}" text-anchor="{anchor}"'+(f' class="ds-{cls}"' if cls else '')+f'>{s}</text>\n'
# Markdown image embeds cannot use the host page's stylesheet.
examples = Path(__file__).with_name('samples')
examples.mkdir(exist_ok=True)
standalone_style = '''<style>
  svg { color: #17212c; background: #fff; fill: none; stroke: currentColor; stroke-width: 1.6; stroke-linejoin: round; }
  @media (prefers-color-scheme: dark) { svg { color: #edf3fb; background: #0d1117; } }
  text { fill: currentColor; stroke: none; font: 14px system-ui, sans-serif; }
  .ds-small { font-size: 12px; }
  .ds-rule { stroke-width: 1; }
  .ds-grid { stroke-width: 1; stroke-opacity: .32; }
  .ds-solid { fill: currentColor; stroke: none; }
  .ds-guide { stroke-width: 1; stroke-dasharray: 4 4; }
  @media (max-width: 500px) { text { font-size: 18px; } .ds-small { font-size: 16px; } }
</style>'''

def fig(n,id,title,desc,h,svg,caption,extra=''):
 global html
 def render_svg(size='', style=''):
  return f'''<svg {size}xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 {h}" role="img" aria-labelledby="{id}-title" aria-describedby="{id}-desc">
<title id="{id}-title">{title}</title>
<desc id="{id}-desc">{desc}</desc>
{style}{svg.strip()}
</svg>'''
 if id != 'ack':
  size = f'width="1050" height="{h*1.5:g}" '
  (examples / f'{id}.svg').write_text(render_svg(size, standalone_style + '\n') + '\n')
 html+=f'''<section>
<h2><span class="index">0{n}</span>{title}</h2>
<figure class="ds" style="--ds-width:700px">
<div class="ds-scroll" tabindex="0" role="region" aria-label="{title}">
{render_svg()}
</div>
{extra}<figcaption>{caption}</figcaption>
</figure>
</section>
'''
ticks=''.join(text(110+i*60,166,i,'small') for i in range(10))
fig(1,'ack','Request and acknowledge','Request rises at 1 ns. Acknowledge rises at 4 ns. Request falls at 6 ns and acknowledge falls at 8 ns. The cursor starts at 4 ns.',198,
'''<path class="ds-grid" d="M110 149H650 M110 142V155 M170 142V155 M230 142V155 M290 142V155 M350 142V155 M410 142V155 M470 142V155 M530 142V155 M590 142V155 M650 142V155"/>
<path class="ds-guide" d="M170 24V142 M350 24V142"/>
<path class="ds-rule" d="M170 30H350 M170 25V35 M350 25V35"/>
<text x="260" y="20" text-anchor="middle">3 ns</text>
<text x="18" y="68" class="ds-label">REQ</text>
<text x="18" y="124" class="ds-label">ACK</text>
<path d="M110 78H166L174 50H466L474 78H650 M110 134H346L354 106H586L594 134H650"/>
<g data-ds-cursor="" data-ds-origin="110" data-ds-step="60" data-ds-unit="ns" transform="translate(350 0)">
<path d="M0 42V142"/><path class="ds-solid" d="M-5 37H5L0 45Z"/>
</g>
'''+ticks+text(380,190,'Time (ns)'),
'ACK rises 3 ns after REQ. Measure the delay between the midpoints of the two rising edges, marked by dashed guides.',
'''<div data-ds-controls hidden><label>Cursor<input type="range" min="0" max="9" value="4"></label><output aria-live="polite">4 ns</output></div>
''')
fig(2,'rc','A first-order low-pass filter','A one kilohm resistor connects the input to the output. A two nanofarad capacitor connects the output to ground.',180,
'''<path d="M96 60H205L213 48L229 72L245 48L261 72L277 48L293 72L301 60H600 M431 60V98 M407 98H455 M407 107H455 M431 107V144 M411 144H451 M418 151H444 M425 158H437"/>
<circle class="ds-solid" cx="431" cy="60" r="4"/>
<circle cx="92" cy="60" r="4"/><circle cx="604" cy="60" r="4"/>
<text x="253" y="30" text-anchor="middle">1 kΩ</text>
<text x="475" y="107">2 nF</text>
<text x="47" y="64">V<tspan dy="4" class="ds-small">in</tspan></text>
<text x="622" y="64">V<tspan dy="4" class="ds-small">out</tspan></text>''',
'The resistor limits charging current. With an ideal source and no load, the time constant is 1 kΩ × 2 nF = 2 µs.')
import math
points=' '.join(f'{90+i*2.75:.2f},{210-180*(1-math.exp(-i/40)):.2f}' for i in range(201))
fig(3,'step','Charging after a voltage step','For an input step from zero to one volt, the output reaches 0.632 volts after 2 microseconds and 0.993 volts after 10 microseconds.',270,
'''<path class="ds-grid" d="M90 30H640M90 120H640"/>
<path class="ds-rule" d="M90 26V210H644"/>
<path class="ds-guide" d="M90 96.22H200V210"/>
<circle class="ds-solid" cx="200" cy="96.22" r="4"/>
<text x="214" y="110">0.632 V</text>
<text transform="translate(24 120) rotate(-90)" text-anchor="middle">Output (V)</text>
'''+f'<polyline points="{points}"/>\n'+''.join(text(75,y+4,s,'small','end') for y,s in [(30,'1.0'),(120,'0.5'),(210,'0.0')])+''.join(text(90+i*55,232,i,'small') for i in range(0,11,2))+text(365,257,'Time (µs)'),
'The dashed guides mark one time constant. The curve uses 1 − exp(−t / 2 µs) for a 1 V step with an initially discharged capacitor.')
grid=['xxxxmmmxxxx','xxmmpppmmxx','xmpppppppmx','mpppppppppm','xmpppppppmx','xxmmpppmmxx','xxxxmmmxxxx']
svg='''<defs>
<pattern id="sweep-hatch" width="6" height="6" patternUnits="userSpaceOnUse">
<path class="ds-rule" d="M0 6L6 0"/>
</pattern>
</defs>
<text transform="translate(59 110) rotate(-90)" text-anchor="middle">Offset (mV)</text>
'''
for j,row in enumerate(grid):
 y=16+j*26
 svg+=text(108,y+18,30-j*10,'small','end')
 for i,c in enumerate(row):
  x=126+42*i
  svg+=f'<rect class="ds-grid" x="{x}" y="{y}" width="42" height="26" fill="{"url(#sweep-hatch)" if c=="m" else "none"}"/>\n'
  if c=='x':svg+=f'<path class="ds-fault" d="M{x+17} {y+9}l8 8m0 -8l-8 8"/>\n'
  if i==5 and j==3:svg+=f'<circle cx="{x+21}" cy="{y+13}" r="7"/>\n'
svg+=''.join(text(147+42*i,219,i-5,'small') for i in range(11))+text(357,244,'Delay (taps)')
fig(4,'sweep','Timing and voltage sweep','At zero offset, delays from minus four through plus four taps pass. At plus or minus 30 millivolts no delay passes. The selected point is zero taps and zero millivolts.',255,svg,
'Empty cells pass, hatching marks marginal results, and crosses mark failures. The ring marks the selected point. At zero offset, nine consecutive delay settings pass.')
html+='''</main>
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
'''
Path(__file__).with_name('index.html').write_text(html)
