# Multi-Agent City Simulation

Simulation where autonomous agents navigate a city, collect resources, and complete goal-based plans.

Built for a university assignment on intelligent agents.

![Simulation](screenshots/simulation.png)

## Features

- Agents explore unknown areas and build internal map representation
- Energy management system with resource collection
- Goal-based planning with building visit sequences
- Knowledge sharing between agents when they meet
- Real-time visualization with agent tracking

## Tech Stack

**Language:** Python 3.11

**Graphics:** Pygame

**Algorithm:** BFS for pathfinding

## Architecture

MVC pattern separating concerns:

- **Model:** City grid and state management
- **View:** Pygame GUI with real-time rendering
- **Controller:** Agent decision logic and simulation control

## How It Works

Each agent starts with 100 energy and a plan of buildings to visit. Every move costs 1 energy. Agents must:

1. Explore unknown areas (grey cells)
2. Collect energy pots when running low (<30 energy)
3. Visit buildings in their assigned order
4. Return home when plan is complete

Pathfinding uses BFS to find shortest routes while avoiding walls and obstacles.

## Running It

```bash
conda create -n city_sim python=3.11
conda activate city_sim
pip install pygame numpy

python main.py
```

## Controls

- **Start** — begin simulation
- **Pause** — pause/resume
- **Step** — advance one step
- **0-9** — select agent to view info

## Project Structure

```
├── main.py
├── src/
│   ├── agent.py
│   ├── building.py
│   ├── city.py
│   ├── gui.py
│   └── statistics.py
└── data/
    ├── map.txt
    └── plans.txt
```

---

University of Piraeus | Intelligent Agents Assignment
