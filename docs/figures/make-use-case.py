from pathlib import Path

W, H = 1800, 1300
blue = "#1F3A5F"
line = "#5A6570"
fill = "#EAF2F8"
text = "#1F2933"

parts = []
parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
parts.append(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')
parts.append(
    f'<rect x="300" y="60" width="1200" height="1150" rx="10" '
    f'fill="#FBFDFE" stroke="{blue}" stroke-width="2"/>'
)
parts.append(
    f'<text x="900" y="105" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" '
    f'font-size="26" font-weight="600" fill="{blue}">Plateforme PFEL</text>'
)


def actor(x, y, label):
    parts.append(f'<circle cx="{x}" cy="{y-48}" r="18" fill="none" stroke="{blue}" stroke-width="2.5"/>')
    parts.append(f'<line x1="{x}" y1="{y-30}" x2="{x}" y2="{y+12}" stroke="{blue}" stroke-width="2.5"/>')
    parts.append(f'<line x1="{x-26}" y1="{y-14}" x2="{x+26}" y2="{y-14}" stroke="{blue}" stroke-width="2.5"/>')
    parts.append(f'<line x1="{x}" y1="{y+12}" x2="{x-22}" y2="{y+48}" stroke="{blue}" stroke-width="2.5"/>')
    parts.append(f'<line x1="{x}" y1="{y+12}" x2="{x+22}" y2="{y+48}" stroke="{blue}" stroke-width="2.5"/>')
    parts.append(
        f'<text x="{x}" y="{y+82}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" '
        f'font-size="25" fill="{text}">{label}</text>'
    )


def usecase(cx, cy, label, rx=200, ry=42):
    parts.append(
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{blue}" stroke-width="2"/>'
    )
    parts.append(
        f'<text x="{cx}" y="{cy+8}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" '
        f'font-size="24" fill="{text}">{label}</text>'
    )


def connect(x1, y1, x2, y2):
    parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{line}" stroke-width="1.6"/>')


c1 = 650
c2 = 1150
v1 = (c1, 200)
s = [(c1, 380), (c1, 520), (c1, 660), (c1, 800), (c1, 940), (c1, 1080)]
t = [(c2, 380), (c2, 520), (c2, 660), (c2, 800)]
a = [(c2, 1000), (c2, 1140)]

visitor_y, student_y, teacher_y, admin_y = 200, 730, 590, 1070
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

connect(180, visitor_y, v1[0] - 200, v1[1])
for pos in s:
    connect(180, student_y, pos[0] - 200, pos[1])
for pos in t:
    connect(1620, teacher_y, pos[0] + 200, pos[1])
for pos in a:
    connect(1620, admin_y, pos[0] + 200, pos[1])

parts.append("</svg>")
Path(__file__).with_name("use-case.svg").write_text("\n".join(parts), encoding="utf-8")
print("use-case.svg written")
