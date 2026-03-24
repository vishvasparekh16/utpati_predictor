class ConsensusEngine:
    def __init__(self, universes):
        self.universes = universes

    def compute(self):
        combined = {}

        for u in self.universes:
            preds = u.get_universe_prediction()

            for k, v in preds.items():
                combined[k] = combined.get(k, 0) + v

        for k in combined:
            combined[k] /= len(self.universes)

        best = max(combined, key=combined.get)

        return {
            "distribution": combined,
            "final_prediction": best,
            "confidence": combined[best]
        }