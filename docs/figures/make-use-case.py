from pathlib import Path

W, H = 1800, 1800
blue = "#1F3A5F"
line = "#5A6570"
fill = "#EAF2F8"
text = "#1F2933"

parts = []
parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
parts.append(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')
parts.append(
    f'<rect x="300" y="60" width="1200" height="1650" rx="10" '
    f'fill="#FBFDFE" stroke="{blue}" stroke-width="2"/>'
)
parts.append(
    f'<text x="900" y="110" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" '
    f'font-size="30" font-weight="600" fill="{blue}">Plateforme PFEL</text>'
)


def actor(x, y, label):
    parts.append(f'<circle cx="{x}" cy="{y-52}" r="20" fill="none" stroke="{blue}" stroke-width="2.8"/>')
    parts.append(f'<line x1="{x}" y1="{y-32}" x2="{x}" y2="{y+14}" stroke="{blue}" stroke-width="2.8"/>')
    parts.append(f'<line x1="{x-29}" y1="{y-15}" x2="{x+29}" y2="{y-15}" stroke="{blue}" stroke-width="2.8"/>')
    parts.append(f'<line x1="{x}" y1="{y+14}" x2="{x-25}" y2="{y+53}" stroke="{blue}" stroke-width="2.8"/>')
    parts.append(f'<line x1="{x}" y1="{y+14}" x2="{x+25}" y2="{y+53}" stroke="{blue}" stroke-width="2.8"/>')
    parts.append(
        f'<text x="{x}" y="{y+92}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" '
        f'font-size="29" fill="{text}">{label}</text>'
    )


def usecase(cx, cy, label, rx=235, ry=48):
    parts.append(
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{blue}" stroke-width="2"/>'
    )
    parts.append(
        f'<text x="{cx}" y="{cy+9}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" '
        f'font-size="28" fill="{text}">{label}</text>'
    )


def connect(x1, y1, x2, y2):
    parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{line}" stroke-width="1.8"/>')


c1 = 650
c2 = 1150
v1 = (c1, 250)
s = [(c1, 440), (c1, 610), (c1, 780), (c1, 950), (c1, 1120), (c1, 1290)]
t = [(c2, 440), (c2, 610), (c2, 780), (c2, 950)]
a = [(c2, 1180), (c2, 1390)]

visitor_y, student_y, teacher_y, admin_y = 250, 865, 700, 1285
actor(150, visitor_y, "Visiteur")
actor(150, student_y, "Étudiant")
actor(1650, teacher_y, "Enseignant")
actor(1650, admin_y, "Administrateur")

usecase(*v1, "Connexion / inscription")
for pos, label in zip(
    s,
    ["Parcourir le catalogue", "S'inscrire / se désinscrire", "Lire les supports",
     "Marquer comme terminé", "Soumettre un devoir", "Consulter les notes"],
):
    usecase(*pos, label)
for pos, label in zip(
    t,
    ["Gérer ses cours", "Publier du contenu", "Noter les soumissions", "Étudiants et progression"],
):
    usecase(*pos, label)
for pos, label in zip(a, ["Gérer utilisateurs et rôles", "Superviser tous les cours"]):
    usecase(*pos, label)

connect(180, visitor_y, v1[0] - 235, v1[1])
for pos in s:
    connect(180, student_y, pos[0] - 235, pos[1])
for pos in t:
    connect(1620, teacher_y, pos[0] + 235, pos[1])
for pos in a:
    connect(1620, admin_y, pos[0] + 235, pos[1])

parts.append("</svg>")
Path(__file__).with_name("use-case.svg").write_text("\n".join(parts), encoding="utf-8")
print("use-case.svg written")
