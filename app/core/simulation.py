from app.core.universe import Universe
import threading


class SimulationManager:
    def __init__(self, num_universes=3, agents=20):
        self.universes = [Universe(agents) for _ in range(num_universes)]

    def step_universe(self, universe):
        universe.step()

    def step(self):
        threads = []

        for u in self.universes:
            t = threading.Thread(target=self.step_universe, args=(u,))
            t.start()
            threads.append(t)

        for t in threads:
            t.join()

    def inject(self, scenario):
        for u in self.universes:
            u.inject_scenario(scenario)

    def get_state(self):
        return [
            {"gen": u.generation, "fitness": u.agents[0].fitness}
            for u in self.universes
        ]