"""Planning hebdomadaire simple."""
JOURS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi"]

def generer(recos, profil):
    if not recos:
        return []
    retenues = recos[:3]
    pomodoro = any(m["id"] == "M03" for m in retenues)
    activites = [m for m in retenues if m["id"] != "M03"] or [{"nom": "Révision libre", "score": 1}]
    nombre = max(1, min(4, profil.minutes_par_jour // 30))
    duree = min(25, profil.minutes_par_jour)
    compte, seances = [0] * len(activites), []
    for i in range(nombre * len(JOURS)):
        k = max(range(len(activites)), key=lambda j: activites[j]["score"] / (compte[j] + 1))
        compte[k] += 1
        seances.append({"jour": JOURS[i // nombre], "matiere": profil.matieres[i % len(profil.matieres)],
                        "methode": activites[k]["nom"],
                        "duree": f"{duree} min" + (" + 5 min de pause" if pomodoro else "")})
    return seances
