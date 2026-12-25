"""Render the repository architecture diagrams as editable SVG and high-resolution PNG.

Writes four files next to this script:

  architecture-schematic.svg / .png   technical schematic: verification and admission flow
  full-architecture.svg / .png        layered overview: producers, artifacts, library, consumers

Requires Pillow and a Segoe UI font (Windows) or DejaVu Sans (Linux). The drawing code is the same for both
outputs, so the SVG and the PNG always show the same boxes and text.
"""
from pathlib import Path
from html import escape
import math
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent
VERSION = '0.5.0'


def _find_font(candidates):
    for c in candidates:
        if Path(c).exists():
            return c
    raise SystemExit('no usable font found; tried: ' + ', '.join(candidates))


FONT = _find_font(['C:/Windows/Fonts/segoeui.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'])
BOLD = _find_font(['C:/Windows/Fonts/segoeuib.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'])
_fonts = {}


def font(bold, size):
    key = (bold, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(BOLD if bold else FONT, size)
    return _fonts[key]


class Canvas:
    def __init__(self, w, h, bg='#f4f7fb'):
        self.w, self.h = w, h
        self.im = Image.new('RGB', (w, h), bg)
        self.d = ImageDraw.Draw(self.im)
        self.svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
                    f'<rect width="100%" height="100%" fill="{bg}"/>']

    def text(self, x, y, s, size=23, color='#23334d', bold=False):
        self.d.text((x, y), s, font=font(bold, size), fill=color)
        self.svg.append(f'<text x="{x}" y="{y + size}" font-family="Segoe UI,Arial,sans-serif" font-size="{size}" '
                        f'font-weight="{700 if bold else 400}" fill="{color}">{escape(s)}</text>')

    def rect(self, x, y, w, h, fill='white', outline='#137e99', width=3, radius=16):
        self.d.rounded_rectangle((x, y, x + w, y + h), radius=radius, fill=fill, outline=outline, width=width)
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" '
                        f'stroke="{outline}" stroke-width="{width}"/>')

    def box(self, x, y, w, h, title, lines, color='#137e99', ts=27, ls=23, step=33, fill='white'):
        self.rect(x, y, w, h, fill=fill, outline=color)
        self.text(x + 22, y + 16, title, ts, color, True)
        for i, s in enumerate(lines):
            self.text(x + 22, y + 16 + ts + 18 + i * step, s, ls)

    def arrow(self, points, color='#69798e', dashed=False):
        for a, b in zip(points, points[1:]):
            self.d.line([a, b], fill=color, width=3)
        a, b = points[-2:]
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        p = [b, (b[0] - 14 * math.cos(ang - .45), b[1] - 14 * math.sin(ang - .45)),
             (b[0] - 14 * math.cos(ang + .45), b[1] - 14 * math.sin(ang + .45))]
        self.d.polygon(p, fill=color)
        self.svg.append('<polyline points="' + ' '.join(f'{x},{y}' for x, y in points)
                        + f'" fill="none" stroke="{color}" stroke-width="3"' + (' stroke-dasharray="7 6"' if dashed else '') + '/>')
        self.svg.append('<polygon points="' + ' '.join(f'{x},{y}' for x, y in p) + f'" fill="{color}"/>')

    def save(self, name):
        self.svg.append('</svg>')
        (OUT / f'{name}.svg').write_text('\n'.join(self.svg), encoding='utf-8')
        self.im.save(OUT / f'{name}.png')
        print(OUT / f'{name}.png')


TEAL, PURPLE, ORANGE, GREY, GREEN, RED, NAVY = '#137e99', '#8b57b2', '#b47619', '#61748b', '#2b8a57', '#b0413e', '#142b49'


def schematic():
    c = Canvas(1800, 2700)
    c.text(65, 35, 'ISONGraphExt', 48, NAVY, True)
    c.text(65, 98, f'TECHNICAL SCHEMATIC  /  Implemented Python architecture v{VERSION}', 26)
    c.text(65, 145, 'Companion files preserve the graph. Verification, admission and authorization are separate operations.', 25)

    c.box(65, 215, 510, 165, '1  PRODUCE', ['Application / domain extraction', 'ISONGraph Core creates graph bytes', 'Core owns nodes, edges and properties'])
    c.box(645, 215, 510, 165, '2  BIND', ['igx.bind / igpv.bind / igdm.bind', 'igp.project: a subgraph plus lineage', 'Compute SHA-256; bind payload digests'])
    c.box(1225, 215, 510, 165, 'REFERENCE RUNTIME', ['Python 3.12+', 'ison-graph == 1.4.1', 'ison-py == 1.2.0'], GREY)
    c.arrow([(575, 297), (645, 297)])
    c.arrow([(900, 380), (900, 425)])

    c.box(65, 425, 510, 215, 'graph.ison', ['Original graph bytes remain unchanged', 'IGX pins artifact_sha256', 'Payloads name the target graph digest', 'Core-only consumers can read directly'])
    c.box(645, 425, 510, 215, 'graph.igx.ison  |  IGX/1', ['Core baseline + conformance receipt', 'Identity claim + serialization profile', 'Capabilities: version / requirement', 'SHA-256 of each declared payload'])
    c.box(1225, 425, 510, 215, 'COMPANION FILES', ['graph.igpv.ison  |  provenance', 'graph.igdm.ison  |  presentation intent', 'graph.igdc.ison  |  consumption hints', 'graph.igar.ison  |  admission receipt'], PURPLE)
    c.arrow([(575, 530), (645, 530)])
    c.arrow([(1155, 530), (1225, 530)])

    c.text(65, 680, 'CONSUMER PATH  /  Python API or python -m isongraph_ext.{igx,igpv,igdm,igdc,igar,igp}', 26, NAVY, True)
    c.box(65, 735, 510, 200, 'SHARED SUPPORT', ['Embedded baselines / port receipts', 'Capability registry / version ranges', 'SHA-256 / canonical ISON writer', 'Strict canonical ISON reader'], GREY)
    c.box(645, 735, 1090, 200, 'IGX VERIFICATION  |  V0–V5', ['V0 runtime match    →    V1 binding shape    →    V2 baseline / corpus', 'V3 receipt references    →    V4 exact source bytes + semantic eligibility', 'V5 required capabilities supported; unknown optional capabilities reported'])
    c.arrow([(1100, 640), (1100, 665), (1190, 665), (1190, 735)])
    c.arrow([(575, 835), (645, 835)])

    c.text(70, 947, 'Each payload verifier invokes IGX verification itself; byte budgets precede parsing.', 22)
    c.arrow([(1190, 935), (1190, 990), (465, 990), (465, 1035)])
    c.arrow([(1190, 990), (1335, 990), (1335, 1035)])
    c.box(65, 1035, 800, 325, 'IGPV/1  |  P0–P5', ['Preflight: graph, payload and supplied-source budgets', 'P0 IGX verify + capability version + payload digest', 'P1 payload schema / row limits; P2 target binding', 'P3 references; P4 target / origin object resolution', 'P5 supplied-source digest, size and locator bounds', 'Tables: artifacts, producers, objects, attributions, derivations', 'Missing origin bytes remain explicitly unverified'], PURPLE)
    c.box(935, 1035, 800, 325, 'IGDM/1  |  D0–D4', ['Preflight: graph and payload byte budgets', 'D0 IGX verify + capability version + payload digest', 'D1 schema / row limits; D2 target binding', 'D3 references / group constraints; D4 object resolution', 'Tables: nodes, edges, groups, members', 'Roles, emphasis, badges, hints and accessibility text', 'Reuses igpv.resolve for graph-object lookup'], ORANGE)

    c.box(65, 1420, 800, 300, 'IGP/1  |  Q0–Q4  |  projection', ['Policy: anchors, allow-lists, direction, depth, budgets', 'Q0 policy bytes + grammar; Q1 source accepted', 'Q2 anchors found; Q3 output limits', 'Q4 recompute (verify_projection only)', 'Output: an ordinary graph + IGPV/1 lineage', 'Structural only; directed simple graphs'], PURPLE)
    c.arrow([(465, 1420), (465, 1360)], PURPLE)
    c.box(935, 1420, 800, 300, 'IGDC/1  |  C0–C4  |  consumption hints', ['Derived by a pure function from a verified IGDM/1 payload', 'C0 bytes; C1 shape; C2 typed addresses (i:7 / s:7)', 'C3 references; C4 re-derivation (Python reference only)', 'C0 to C3: well-formed, not verified', 'The document carries no verdict'], ORANGE)
    c.arrow([(1335, 1360), (1335, 1420)], ORANGE)

    c.box(65, 1775, 1670, 270, 'IGAR/1  |  R0–R6  |  admission receipt', ['issue records what one verifier computed: target, binding, payload and optional IGDC/1 hints, under a named verifier profile',
                                                                           'R0 bytes; R1 shape; R2 consistency  (inspect)        R3 subject: the exact bytes supplied  (subject)',
                                                                           'R4 policy: the receipt claims an acceptable verifier, profile and baseline  (policy; not a trust decision)',
                                                                           'R5 delivery: receipt bytes pinned by the consumer; authorize_hints is the only authorization  (authorize)',
                                                                           'R6 recompute: re-run under the named profile and compare bytes  (recompute; Python reference only)',
                                                                           'Unsigned, no freshness; a rejection is recorded as content and never approves anything'], RED)
    c.arrow([(1335, 1720), (1335, 1775)], RED)
    c.arrow([(465, 1720), (465, 1750), (700, 1750), (700, 1775)], RED, True)

    c.box(65, 2100, 800, 150, 'VERIFICATION OUTPUTS', ['IGX / IGPV / IGDM / IGP reports; IGDC checks', 'Full or limited semantics; object resolution full or skipped'], TEAL)
    c.box(935, 2100, 800, 150, 'AUTHORIZATION  |  authorize_hints', ['Pinned receipt + exact bytes + policy match, together', 'Returns the only TrustedAdmission; a match alone is not trust'], RED)
    c.arrow([(465, 2045), (465, 2100)])
    c.arrow([(1335, 2045), (1335, 2100)], RED)

    c.box(65, 2295, 800, 220, 'ADMISSION POLICY  |  A1–A3', ['verify_and_admit passes the fresh IGX result to admit', 'A1 baseline currency; A2 identity-claim admissibility', 'A3 consumer posture reporting', 'Returns admitted / denied, code, posture and reasons'])
    c.box(935, 2295, 800, 220, 'EXTERNAL APPLICATION / VIEWER', ['Application decides domain policy and user experience', 'Viewer consumes graph + authorized hints and intent', 'Layout, styling, interaction and rendering live here', 'Example consumer: examples/igdm_to_svg.py'], ORANGE)
    c.arrow([(465, 2250), (465, 2295)])
    c.arrow([(865, 2405), (935, 2405)])
    c.arrow([(1335, 2250), (1335, 2295)], RED)

    c.text(65, 2545, 'CONTRACT BOUNDARIES', 26, NAVY, True)
    c.text(65, 2587, 'Offline verification • No graph rewriting • No renderer in the extension library • Receipts and hint documents are unsigned', 23)
    c.text(65, 2623, 'Binding proves consistency, not authorship. Provenance records origins, not factual truth.', 23)
    c.text(65, 2659, 'Reserved: cross-port identity; revision / delta / DAG capabilities are not implemented.', 20, GREY)
    c.save('architecture-schematic')


def overview():
    c = Canvas(1800, 1515, '#eef3f9')
    c.rect(0, 0, 1800, 110, fill=NAVY, outline=NAVY, radius=0)
    c.text(60, 24, 'ISONGraphExt  |  Full Architecture', 52, 'white', True)
    c.text(1180, 22, 'Python 3.12+ offline reference library', 30, 'white', True)
    c.text(1180, 62, f'Version {VERSION}   |   ison-graph 1.4.1, ison-py 1.2.0', 28, '#cfe3f5')

    def layer(y, h, label, sub):
        c.rect(30, y, 1740, h, fill='#fbfdff', outline=NAVY, width=3, radius=18)
        c.rect(30, y, 250, h, fill=NAVY, outline=NAVY, radius=18)
        c.text(50, y + 18, label, 30, 'white', True)
        c.text(50, y + 60, sub, 22, '#cfe3f5')

    layer(135, 120, 'Producer', 'Application layer')
    c.text(320, 152, 'Produces graph bytes with ISONGraph Core', 30, NAVY, True)
    c.text(320, 198, 'The application creates a graph and any companion files; Core owns nodes, edges and properties.', 24)
    c.arrow([(900, 255), (900, 290)])

    layer(290, 270, 'Artifacts', 'Files on disk')
    cols = [(300, 'graph.ison', 'Core graph', GREY, ['Original bytes', 'Never modified']),
            (542, 'graph.igx.ison', 'IGX/1 binding', TEAL, ['Pins graph SHA-256', 'Core baseline + receipt', 'Identity claim', 'Capability digests']),
            (784, 'graph.igpv.ison', 'IGPV/1 provenance', PURPLE, ['Source attribution', 'Spans and lineage', 'Names target digest']),
            (1026, 'graph.igdm.ison', 'IGDM/1 datamatics', ORANGE, ['Presentation intent', 'Roles, groups, hints', 'No colours or fonts']),
            (1268, 'graph.igdc.ison', 'IGDC/1 hints', ORANGE, ['Derived from IGDM/1', 'Typed ids i:7 / s:7', 'Well-formed only']),
            (1510, 'graph.igar.ison', 'IGAR/1 receipt', RED, ['What a verifier ran', 'Unsigned; pin it', 'Rejection is content'])]
    for x, name, sub, col, lines in cols:
        c.box(x, 310, 232, 200, name, [sub] + lines, col, ts=20, ls=18, step=28)
    c.text(300, 524, 'IGP/1 projection emits an ordinary graph plus IGPV/1 lineage. Each companion is optional.', 21, GREY)
    c.arrow([(900, 560), (900, 595)])

    layer(595, 565, 'Library', 'Offline, Python')
    c.box(305, 615, 420, 90, 'Python API  /  CLI', ['python -m isongraph_ext.<module>'], NAVY, ts=24, ls=19)
    chips = [(745, 'IGX', 'verify V0–V5', TEAL), (955, 'IGPV', 'verify P0–P5', PURPLE), (1165, 'IGDM', 'verify D0–D4', ORANGE),
             (1375, 'IGP', 'project Q0–Q4', PURPLE)]
    for x, t, s, col in chips:
        c.box(x, 615, 195, 90, t + '/1', [s], col, ts=24, ls=20)
    c.box(1585, 615, 175, 90, 'strict_ison', ['shared reader'], GREY, ts=22, ls=18)
    c.box(305, 730, 590, 130, 'IGDC/1  |  C0–C4', ['derive / verify; C4 re-derives from the', 'verified IGDM/1 payload (Python only)'], ORANGE, ts=24, ls=20, step=28)
    c.box(915, 730, 845, 130, 'IGAR/1  |  R0–R6', ['issue / inspect / subject / policy / authorize / recompute', 'authorize_hints: the only authorization (pin + bytes + policy)'], RED, ts=24, ls=20, step=28)
    c.box(305, 880, 420, 150, 'Shared support', ['SHA-256, canonical ISON writer', 'Capability registry', 'Embedded Core baselines + receipts'], GREY, ts=24, ls=19, step=27)
    c.box(745, 880, 420, 150, 'Admission policy  |  A1–A3', ['A1 baseline currency', 'A2 identity-claim admissibility', 'A3 consumer posture'], TEAL, ts=24, ls=19, step=27)
    c.box(1185, 880, 575, 150, 'Trust boundary', ['Receipts and hints are unsigned, no freshness.', 'A policy match is not trust; the delivery', 'channel and the pins belong to the consumer.'], RED, ts=24, ls=19, step=27)
    c.text(305, 1045, 'Every verifier reports the first failing step with a stable code. Byte and row limits precede parsing (IGX/1 has none).', 21, GREY)
    c.text(305, 1078, 'Limits do not bound memory: apply process-level controls (docs/resource-limits.md).', 21, GREY)
    c.text(305, 1111, 'Not implemented: revision, delta (IGRV/1, IGD/1: non-normative proposal), DAG projection, cross-port identity.', 21, GREY)
    c.arrow([(900, 1160), (900, 1195)])

    layer(1195, 220, 'Consumers', 'External')
    for x, t, lines, col in [(305, 'Verification reports', ['IGX / IGPV / IGDM / IGP results', 'Admission decision A1–A3'], TEAL),
                             (745, 'Application policy', ['Allow, warn or reject', 'Uses TrustedAdmission for hints'], RED),
                             (1185, 'Viewer / renderer', ['Graph + authorized hints and intent', 'Rendering lives outside Ext'], ORANGE)]:
        c.box(x, 1215, 405 if x < 1185 else 575, 180, t, lines, col, ts=24, ls=20, step=30)
    c.rect(30, 1435, 1740, 50, fill=NAVY, outline=NAVY, radius=12)
    c.text(60, 1445, 'Graph remains unchanged   •   Offline verification   •   Rendering belongs to consumers', 26, 'white', True)
    c.save('full-architecture')


if __name__ == '__main__':
    schematic()
    overview()
