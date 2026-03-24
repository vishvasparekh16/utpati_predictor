import random
from app.core.agent import Agent


class Universe:
    def __init__(self, num_agents=20):
        self.agents = [Agent() for _ in range(num_agents)]
        self.generation = 0
        self.scenario = None

    def inject_scenario(self, scenario):
        self.scenario = scenario

    def step(self):
        # 🔥 DEBATE NETWORK
        for a in self.agents:
            others = random.sample(self.agents, min(5, len(self.agents)))

            for b in others:
                if a != b:
                    a.interact(b)

            if self.scenario:
                a.update_memory_matrix(self.scenario, random.choice([
                    "market_up", "market_down"
                ]))

        for a in self.agents:
            a.evaluate_fitness()

        self.evolve()
        self.generation += 1

    def evolve(self):
        self.agents.sort(key=lambda x: x.fitness, reverse=True)
        top = self.agents[:len(self.agents)//2]

        children = []

        while len(children) < len(top):
            pa, pb = random.choice(top), random.choice(top)
            c = Agent()

            c.memory_matrix.update(pa.memory_matrix)
            c.memory_matrix.update(pb.memory_matrix)
            c.wnn.update(pa.wnn)
            c.wnn.update(pb.wnn)

            c.mutate()
            c.evaluate_fitness()

            self.reverse_learn(c, pa)
            self.reverse_learn(c, pb)

            children.append(c)

        self.agents = top + children

    def reverse_learn(self, child, parent):
        if child.fitness <= parent.fitness:
            return

        parent.memory_matrix.update(child.memory_matrix)
        parent.wnn.update(child.wnn)

        for e, w in child.brain.edges.items():
            parent.brain.edges[e] = parent.brain.edges.get(e, 0) + w * 0.5

    def get_universe_prediction(self):
        res = {}
        for a in self.agents:
            p = a.predict()
            res[p] = res.get(p, 0) + 1

        total = sum(res.values())
        return {k: v / total for k, v in res.items()}