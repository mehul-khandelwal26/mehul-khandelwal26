"""Regenerate assets/hero.svg with Python 3.9+ and the standard library."""
from math import cos, sin, tau
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[1] / "assets" / "hero.svg"
LINES, FRAMES, SECONDS = 21, 20, 14
LEFT, WIDTH, STEP = 350, 550, 25
TRACK = 8


def height(x, line, t):
    """A signed amplitude fans the strands out around a moving centre."""
    u = x / WIDTH
    a = 2 * line / (LINES - 1) - 1
    phase = tau * (2.22 * u - .155 + .08 * a * u)
    phase += .43 * sin(t + 4 * u) + .18 * a * cos(t - 5 * u)
    # Offset neighbouring strands gently while retaining the shared envelope.
    phase += .075 * sin(5*a + 7*u - t) + .028 * cos(9*a - 4*u + 2*t)
    envelope = 47 + 11 * cos(t - 9 * u + 2) + 5 * sin(2*t + 7*u)
    envelope += 3.2 * sin(4*a + 6*u + t)
    centre = 10 * sin(tau * 1.6 * u - t) - 5 * cos(tau * 3 * u + t)
    return 115 + centre + a * envelope * sin(phase) + 12 * (1-a*a) * sin(3*phase/2 + t)


def knots(line, t):
    # Cubic Hermite interpolation. S reflects the previous handle at each knot.
    def y(x):
        return height(x, line, t)

    def handle(x):
        return (y(x + .1) - y(x - .1)) * STEP / .6

    return [(round(y(x), 1), round(y(x)-handle(x), 1))
            for x in range(0, WIDTH+1, STEP)]


def curve(points):
    start, control = points[0]
    d = f'M0 {start}C{STEP/3:.3f} {2*start-control:.1f}'
    for i, (end, incoming) in enumerate(points[1:], 1):
        x = i * STEP
        d += (' ' if i == 1 else 'S') + f'{x-STEP/3:.3f} {incoming} {x} {end}'
    return d


def animate(attribute, values):
    return (f'<animate attributeName="{attribute}" dur="{SECONDS}s" '
            f'repeatCount="indefinite" values="{";".join(values + values[:1])}"/>')


def particle(frames, progress):
    """Evaluate the actual cubic on the linearly interpolated SMIL path."""
    x = WIDTH * (.5 + .37 * cos(tau*progress - 1.08))
    segment = int(x / STEP)
    u = x / STEP - segment
    v = 1 - u

    def sample(points):
        y0, incoming = points[segment]
        y3, y2 = points[segment+1]
        y1 = 2*y0 - incoming
        return v**3*y0 + 3*v*v*u*y1 + 3*v*u*u*y2 + u**3*y3

    frame, blend = divmod(progress * len(frames), 1)
    i = int(frame)
    y = (1-blend)*sample(frames[i]) + blend*sample(frames[(i+1) % len(frames)])
    return f'{x:.2f}', f'{y:.2f}'


def flow(moving):
    parts = []
    for line in range(LINES):
        frames = [knots(line, tau*i/FRAMES) for i in range(FRAMES if moving else 1)]
        if line == TRACK:
            track = frames
        paths = [curve(frame) for frame in frames]
        motion = animate('d', paths) if moving else ''
        parts.append(f'<path d="{paths[0]}">{motion}</path>')
    parts = ['<g fill="none" stroke="url(#spectrum)" stroke-width=".8">',
             *parts, '</g>']
    samples = FRAMES * 20 if moving else 1
    coords = [particle(track, i/samples) for i in range(samples)]
    x, y = coords[0]
    motion = ''.join(animate(k, list(v)) for k, v in zip(('cx', 'cy'), zip(*coords))) if moving else ''
    for r, fill, opacity in [(44, 'url(#halo)', .82), (4, '#ffdd63', 1)]:
        parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" opacity="{opacity}">{motion}</circle>')
    return '\n'.join(parts)


def render():
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 230" width="900" height="230" role="img" aria-labelledby="title description">
<title id="title">Mehul Khandelwal — Harmonic Flow</title>
<desc id="description">CSE at SVNIT Surat · Class of 2029. Python and C++. A golden point follows interwoven purple, pink and amber waves.</desc>
<style>
.still {{ display:none }}
@media (prefers-reduced-motion: reduce) {{
  .live {{ display:none }}
  .still {{ display:inline }}
}}
@media (max-width: 520px) {{
  .copy {{ transform:translate(20px,115px) scale(1.56) }}
  .education {{ font-size:21px }}
  .languages {{ font-size:22px }}
  .waves {{ transform:translate(560px,0) scale(.618,1.12) translate(0,-12.32px) }}
  .waves path {{ stroke-width:1.1 }}
}}
</style>
<defs>
<linearGradient id="spectrum">
  <stop stop-color="#8150ff" stop-opacity="0"/>
  <stop offset=".17" stop-color="#b347ff" stop-opacity=".85"/>
  <stop offset=".32" stop-color="#d05aff" stop-opacity=".75"/>
  <stop offset=".48" stop-color="#ff86ae" stop-opacity=".8"/>
  <stop offset=".68" stop-color="#ff9142" stop-opacity=".86"/>
  <stop offset=".76" stop-color="#ffb135" stop-opacity=".96"/>
  <stop offset=".85" stop-color="#ff7226" stop-opacity=".74"/>
  <stop offset=".93" stop-color="#ff692d" stop-opacity=".21"/>
  <stop offset=".97" stop-color="#ff692d" stop-opacity=".035"/>
  <stop offset=".995" stop-color="#ff692d" stop-opacity="0"/>
</linearGradient>
<radialGradient id="halo">
  <stop stop-color="#ffda46"/>
  <stop offset=".15" stop-color="#ffad16" stop-opacity=".6"/>
  <stop offset=".45" stop-color="#ff7818" stop-opacity=".16"/>
  <stop offset="1" stop-color="#ff7818" stop-opacity="0"/>
</radialGradient>
</defs>
<rect width="900" height="230" fill="#0a0d12"/>
<g class="copy" transform="translate(36 115)" font-family="system-ui, -apple-system, BlinkMacSystemFont, Segoe UI, Roboto, Helvetica, Arial, sans-serif">
  <text y="-14" fill="#f6f8fa" font-size="36" font-weight="700" letter-spacing="-.8">Mehul Khandelwal</text>
  <text class="education" y="19" fill="#d1d9e0" font-size="18">CSE at SVNIT Surat · Class of 2029</text>
  <text class="languages" y="50" fill="#d398ff" font-size="19" font-family="Consolas, monospace" font-weight="bold">Python / C++</text>
</g>
<g class="waves" transform="translate({LEFT} 0)">
<g class="live">
{flow(True)}
</g>
<g class="still">
{flow(False)}
</g>
</g>
</svg>
"""


if __name__ == "__main__":
    OUTPUT.write_bytes(render().encode("utf-8"))
