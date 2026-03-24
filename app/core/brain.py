import uuid
import random


class Node:
    def __init__(self, concept):
        self.id = str(uuid.uuid4())
        self.concept = concept
        self.activation = 0


class BrainGraph:
    def __init__(self):
        self.nodes = {}
        self.edges = {}

    def get_or_create_node(self, concept):
        for n in self.nodes.values():
            if n.concept == concept:
                return n

        node = Node(concept)
        self.nodes[node.id] = node
        return node

    def connect(self, a, b):
        key = (a.id, b.id)
        self.edges[key] = self.edges.get(key, 0) + 0.1

    def learn(self, c1, c2):
        n1 = self.get_or_create_node(c1)
        n2 = self.get_or_create_node(c2)
        self.connect(n1, n2)

    def activate(self, concept):
        for n in self.nodes.values():
            n.activation = 0

        for n in self.nodes.values():
            if concept in n.concept:
                n.activation = 1

        for (a, b), w in self.edges.items():
            if self.nodes[a].activation > 0:
                self.nodes[b].activation += w

        return sorted(self.nodes.values(), key=lambda x: x.activation, reverse=True)

    def mutate(self):
        nodes = list(self.nodes.values())
        if len(nodes) > 1:
            a, b = random.sample(nodes, 2)
            self.connect(a, b)