import uuid
import random
from app.core.brain import BrainGraph

ROLES = ["trader", "policymaker", "civilian", "analyst"]

ROLE_WEIGHT = {
    "trader": 1.2,
    "policymaker": 1.3,
    "civilian": 0.9,
    "analyst": 1.4
}


class Agent:
    def __init__(self):
        self.id = str(uuid.uuid4())
        self.brain = BrainGraph()

        self.wnn = {}
        self.memory_matrix = {}

        self.role = random.choice(ROLES)
        self.reputation = random.uniform(0.3, 0.7)

        self.fitness = 0

        # 🔥 THINKING LOG
        self.thoughts = []

    # ---------- MEMORY ----------
    def update_memory_matrix(self, inp, out, weight=1):
        if inp not in self.memory_matrix:
            self.memory_matrix[inp] = {}
        self.memory_matrix[inp][out] = self.memory_matrix[inp].get(out, 0) + weight

    def matrix_predict(self, inp):
        if inp not in self.memory_matrix:
            return None
        return max(self.memory_matrix[inp], key=self.memory_matrix[inp].get)

    # ---------- WNN ----------
    def learn_wnn(self, inp, ctx, out):
        self.wnn[(inp, ctx)] = out

    def wnn_predict(self, inp, ctx):
        return self.wnn.get((inp, ctx))

    # ---------- THINKING ----------
    def think(self, inp):
        reasoning = []

        reasoning.append(inp)

        # matrix layer
        r = self.matrix_predict(inp)
        if r:
            reasoning.append(r)
            return reasoning

        # wnn layer
        r = self.wnn_predict(inp, "market")
        if r:
            reasoning.append(r)
            return reasoning

        # brain layer
        activated = self.brain.activate(inp)
        if activated:
            reasoning.append(activated[0].concept)

        return reasoning

    # ---------- PREDICTION ----------
    def predict(self, topic=None):
        inp = topic if topic else random.choice(["war", "inflation_up", "market_down"])

        reasoning = self.think(inp)

        # store last thoughts (limit size)
        self.thoughts.append(" → ".join(reasoning))
        if len(self.thoughts) > 5:
            self.thoughts.pop(0)

        output = reasoning[-1]

        self.learn_wnn(inp, "market", output)
        self.update_memory_matrix(inp, output)

        return output

    # ---------- MESSAGE ----------
    def generate_message(self):
        topic = random.choice(["war", "inflation_up", "market_down"])
        opinion = self.predict(topic)

        return {
            "agent": self,
            "topic": topic,
            "opinion": opinion,
            "confidence": random.uniform(0.5, 1.0),
            "reputation": self.reputation
        }

    def receive_message(self, msg):
        weight = msg["confidence"] * msg["reputation"]
        self.update_memory_matrix(msg["topic"], msg["opinion"], weight)

    # ---------- DEBATE ----------
    def debate(self, other, topic):
        my_op = self.predict(topic)
        other_op = other.predict(topic)

        if my_op == other_op:
            return

        my_score = self.reputation * ROLE_WEIGHT[self.role]
        other_score = other.reputation * ROLE_WEIGHT[other.role]

        if my_score > other_score:
            other.update_memory_matrix(topic, my_op, 2)
            self.reputation += 0.02
            other.reputation -= 0.02
        else:
            self.update_memory_matrix(topic, other_op, 2)
            other.reputation += 0.02
            self.reputation -= 0.02

        self.reputation = max(0.1, min(1.0, self.reputation))
        other.reputation = max(0.1, min(1.0, other.reputation))

    # ---------- INTERACTION ----------
    def interact(self, other):
        topic = random.choice(["war", "inflation_up", "market_down"])

        self.brain.learn(topic, self.predict(topic))
        self.debate(other, topic)

    # ---------- FITNESS ----------
    def evaluate_fitness(self):
        self.fitness = len(self.memory_matrix) + len(self.brain.edges)

    def mutate(self):
        self.brain.mutate()