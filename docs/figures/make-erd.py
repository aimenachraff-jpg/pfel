from pathlib import Path

W, H = 1600, 1300
blue = "#1F3A5F"
line = "#5A6570"
fill = "#EAF2F8"
text = "#1F2933"

parts = []
parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
parts.append(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')


def entity(cx, cy, name, w=260, h=90):
    x = cx - w / 2
    y = cy - h / 2
    parts.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{fill}" stroke="{blue}" stroke-width="2.2"/>'
    )
    parts.append(
        f'<text x="{cx}" y="{cy + 10}" text-anchor="middle" '
        f'font-family="Segoe UI, Arial, sans-serif" font-size="30" '
        f'font-weight="600" fill="{blue}">{name}</text>'
    )


def relationship(points, label, label_xy, one_xy, many_xy, anchor="middle"):
    pts = " ".join(f"{x},{y}" for x, y in points)
    parts.append(
        f'<polyline points="{pts}" fill="none" stroke="{line}" stroke-width="2"/>'
    )
    parts.append(
        f'<text x="{label_xy[0]}" y="{label_xy[1]}" text-anchor="{anchor}" '
        f'font-family="Segoe UI, Arial, sans-serif" font-size="24" fill="{text}">{label}</text>'
    )
    parts.append(
        f'<text x="{one_xy[0]}" y="{one_xy[1]}" text-anchor="middle" '
        f'font-family="Segoe UI, Arial, sans-serif" font-size="28" font-weight="700" '
        f'fill="{blue}">1</text>'
    )
    parts.append(
        f'<text x="{many_xy[0]}" y="{many_xy[1]}" text-anchor="middle" '
        f'font-family="Segoe UI, Arial, sans-serif" font-size="28" font-weight="700" '
        f'fill="{blue}">*</text>'
    )


entity(800, 120, "USER")
entity(1350, 120, "NOTIFICATION")
entity(250, 420, "ENROLLMENT")
entity(800, 420, "COURSE")
entity(1350, 420, "ANNOUNCEMENT", 300)
entity(250, 740, "MATERIAL")
entity(800, 740, "ASSIGNMENT")
entity(250, 1060, "MATERIALCOMPLETION", 360)
entity(800, 1060, "SUBMISSION")

relationship([(800, 165), (800, 375)], "enseigne", (825, 270), (812, 190), (812, 355), "start")
relationship([(850, 165), (850, 300), (100, 300), (100, 420), (120, 420)], "rejoint", (500, 288), (862, 190), (112, 405))
relationship([(670, 420), (380, 420)], "accueille", (525, 402), (650, 408), (400, 408))
relationship([(720, 465), (340, 695)], "contient", (520, 585), (730, 485), (350, 675))
relationship([(800, 465), (800, 695)], "contient", (825, 585), (812, 490), (812, 670), "start")
relationship([(930, 420), (1200, 420)], "diffuse", (1075, 405), (950, 408), (1180, 408))
relationship([(900, 165), (1220, 375)], "publie", (1080, 260), (915, 185), (1205, 360))
relationship([(930, 120), (1220, 120)], "obtient", (1075, 105), (950, 108), (1200, 108))
relationship([(250, 785), (250, 1015)], "suivi par", (275, 900), (262, 810), (262, 990), "start")
relationship([(670, 120), (40, 120), (40, 1060), (70, 1060)], "effectue", (52, 600), (650, 108), (55, 1048), "start")
relationship([(800, 785), (800, 1015)], "obtient", (825, 900), (812, 810), (812, 990), "start")
relationship([(930, 170), (1560, 170), (1560, 1180), (800, 1180), (800, 1105)], "effectue", (1100, 1165), (950, 158), (812, 1168))

parts.append(
    f'<text x="40" y="1245" font-family="Segoe UI, Arial, sans-serif" font-size="22" '
    f'fill="{line}">1 = un, * = plusieurs</text>'
)
parts.append("</svg>")
Path(__file__).with_name("erd.svg").write_text("\n".join(parts), encoding="utf-8")
print("erd.svg written")
