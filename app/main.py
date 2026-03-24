from fastapi import FastAPI
from app.core.simulation import SimulationManager
from app.core.consensus import ConsensusEngine
from app.core.news import NewsIngestor
import threading
import random
import time

app = FastAPI()

sim = {"manager": None, "running": False}
news_engine = NewsIngestor()


# ⚡ PARALLEL SAFE LOOP
def loop():
    while sim["running"]:
        sim["manager"].step()
        time.sleep(0.3)


@app.post("/start")
def start():
    sim["manager"] = SimulationManager(num_universes=3, agents=30)
    sim["running"] = True

    threading.Thread(target=loop, daemon=True).start()

    return {"msg": "started"}


@app.post("/stop")
def stop():
    sim["running"] = False
    return {"msg": "stopped"}


# 🔥 AUTO NEWS → SCENARIO
@app.post("/auto-inject")
def auto_inject():
    headlines = news_engine.fetch_news()
    scenarios = news_engine.extract_scenarios_llm(headlines)

    for s in scenarios:
        sim["manager"].inject(s)

    return {
        "headlines": headlines[:5],
        "scenarios": scenarios
    }


@app.get("/state")
def state():
    if not sim["manager"]:
        return {"msg": "not running"}

    universes = sim["manager"].universes
    consensus = ConsensusEngine(universes).compute()

    return {
        "universes": sim["manager"].get_state(),
        "consensus": consensus
    }


# 📊 VISUALIZATION DATA
@app.get("/visualization")
def visualization():
    if not sim["manager"]:
        return {}

    data = []

    for u in sim["manager"].universes:
        for a in u.agents:
            data.append({
                "role": a.role,
                "reputation": a.reputation,
                "fitness": a.fitness,
                "memory_size": len(a.memory_matrix)
            })

    return {"agents": data}


@app.get("/graph")
def graph():
    if not sim["manager"]:
        return {}

    nodes = []
    edges = []

    for u_index, u in enumerate(sim["manager"].universes):
        for a in u.agents:
            nodes.append({
                "id": a.id,
                "role": a.role,
                "reputation": a.reputation,
                "fitness": a.fitness,
                "thoughts": a.thoughts  # 🔥 NEW
            })

        for _ in range(len(u.agents)):
            a, b = random.sample(u.agents, 2)
            edges.append({
                "source": a.id,
                "target": b.id
            })

    return {"nodes": nodes, "edges": edges}