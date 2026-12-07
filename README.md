# Campus PathFinder – Smart Campus Navigation System

Campus PathFinder is a Streamlit application that helps students, faculty, and visitors find the shortest walking route between locations on a college campus.

## Features

- Select a starting location and destination.
- Find the shortest route using Dijkstra's algorithm through NetworkX.
- See route distance, estimated walking time, connected locations, and turn-by-turn steps.
- Explore the campus as a weighted graph of locations and walking paths.
- View the calculated route on an interactive-style campus map.

## Tech stack

- Python
- Streamlit
- NetworkX

## Run locally

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

Open the local URL shown by Streamlit, usually `http://localhost:8501`.

## Graph model

- **Vertices:** campus locations such as classrooms, laboratories, libraries, dining, and parking.
- **Edges:** walkable paths connecting locations.
- **Weights:** path distance in metres.
- **Algorithm:** NetworkX's weighted shortest-path implementation, which uses Dijkstra's algorithm for non-negative edge weights.

The sample campus data is defined near the top of [app.py](./app.py) and can be replaced with real campus map data.
