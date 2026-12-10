"""Calcul des scores et classement des méthodes."""

def classer(base, trace, principale):
    poids, resultat = base.poids, []
    for mid, methode in base.methodes.items():
        regles = [r for r in trace if r["conclusion"] in (f"propose:{mid}", f"renforce:{mid}")]
        if not any(r["conclusion"].startswith("propose") for r in regles):
            continue
        difficultes = sorted({r["difficulte"] for r in regles if "difficulte" in r})
        score = sum(poids["difficulte_principale" if d == principale else "difficulte_secondaire"]
                    for d in difficultes)
        types = {r["type"] for r in regles}
        if "matiere" in types:
            score += poids["matiere"]
        if types & {"habitude", "preference"}:
            score += poids["habitude_preference"]
        # Ajoute les règles intermédiaires (D..) qui ont produit les besoins utilisés
        besoins = {c for r in regles for c in r["conditions"] if c.startswith("besoin:")}
        chaine = [r for r in trace if r["conclusion"] in besoins] + regles
        resultat.append({**methode, "score": score, "difficultes": difficultes, "regles": chaine})
    resultat.sort(key=lambda m: (-m["score"], principale not in m["difficultes"],
                                 -len(m["difficultes"]), m["id"]))
    return resultat
