# Multi-Agent City Simulation

A simulation where autonomous agents navigate a city, collect resources, and complete goal-based plans.

Built for a university assignment on intelligent agents.

![Simulation](screenshots/simulation.png)

## What it does

Agents spawn in a grid-based city and need to:
- Explore unknown areas of the map
- Collect energy pots to stay alive
- Visit specific buildings in a given order (their "plan")
- Return home when done

Each agent has limited energy (starts at 100, loses 1 per move). If energy drops below 30, they prioritize finding energy pots. Agents can also share map knowledge when they meet.

## How it works

**Pathfinding:** Uses BFS to find the shortest route to any target while avoiding walls and obstacles.

**Decision making:** Each step, the agent decides what to do based on:
- Current energy level
- Known vs unknown areas
- Remaining buildings to visit
- Available resources nearby

**Exploration:** Agents gradually reveal the map as they move. Grey cells are unknown, white cells have been explored.

## Running it

Needs Python 3.11 and Pygame.

```bash
# Create environment
conda create -n city_sim python=3.11
conda activate city_sim
pip install pygame numpy

# Run
python main.py
```

## Controls

- **Start** - begin simulation
- **Pause** - pause/resume
- **Step** - advance one step at a time
- **0-9 keys** - select agent to view their info

## Project structure

```
city_simulation/
├── main.py              # Entry point
├── src/
│   ├── agent.py         # Agent logic and decision making
│   ├── building.py      # Building definitions
│   ├── city.py          # City/map model
│   ├── gui.py           # Pygame visualization
│   └── statistics.py    # Logging and stats
└── data/
    ├── map.txt          # City layout
    ├── plans.txt        # Agent plans
    └── simulation_stats.json
```

## Limitations

- Agents can get stuck in certain map layouts
- May run out of energy before completing plan
- Simple exploration strategy (not optimal)
