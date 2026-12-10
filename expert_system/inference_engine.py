"""Moteur d'inférence à chaînage avant."""

class MoteurInference:
    def __init__(self, base):
        self.base = base

    def inferer(self, faits):
        """Retourne la trace des règles déclenchées, dans l'ordre."""
        faits, trace, faites = set(faits), [], set()
        nouveau = True
        while nouveau:
            nouveau = False
            for r in self.base.regles:
                if r["id"] not in faites and set(r["conditions"]) <= faits:
                    faites.add(r["id"])
                    faits.add(r["conclusion"])
                    trace.append(dict(r))
                    nouveau = True
        return trace
