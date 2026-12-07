"""Campus PathFinder - smart campus navigation with Dijkstra's algorithm."""

from __future__ import annotations

from typing import Iterable

import networkx as nx
import streamlit as st


st.set_page_config(
    page_title="Campus PathFinder",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded",
)


LOCATIONS = {
    "Main Gate": {"icon": "🚪", "category": "Entrance", "description": "The main entrance to campus."},
    "Admin Block": {"icon": "🏛️", "category": "Administration", "description": "Administrative offices and student services."},
    "Central Library": {"icon": "📚", "category": "Academic", "description": "Quiet study spaces, books, and digital resources."},
    "Science Labs": {"icon": "🧪", "category": "Academic", "description": "Laboratories for science and engineering classes."},
    "Lecture Hall": {"icon": "🎓", "category": "Academic", "description": "Large lecture rooms for campus events and classes."},
    "Innovation Hub": {"icon": "💡", "category": "Academic", "description": "Collaborative workspace for projects and startups."},
    "Student Center": {"icon": "👥", "category": "Student Life", "description": "Clubs, student support, and common areas."},
    "Campus Canteen": {"icon": "🍽️", "category": "Dining", "description": "Affordable meals, snacks, and refreshments."},
    "Sports Complex": {"icon": "🏟️", "category": "Recreation", "description": "Indoor and outdoor sports facilities."},
    "Parking Area": {"icon": "🅿️", "category": "Transport", "description": "Visitor and two-wheeler parking."},
}

EDGES = [
    ("Main Gate", "Admin Block", 120),
    ("Main Gate", "Parking Area", 80),
    ("Main Gate", "Student Center", 210),
    ("Admin Block", "Central Library", 150),
    ("Admin Block", "Lecture Hall", 180),
    ("Admin Block", "Student Center", 130),
    ("Central Library", "Science Labs", 110),
    ("Central Library", "Lecture Hall", 90),
    ("Central Library", "Innovation Hub", 160),
    ("Science Labs", "Innovation Hub", 100),
    ("Science Labs", "Campus Canteen", 140),
    ("Lecture Hall", "Student Center", 120),
    ("Lecture Hall", "Campus Canteen", 170),
    ("Innovation Hub", "Student Center", 100),
    ("Innovation Hub", "Sports Complex", 230),
    ("Student Center", "Campus Canteen", 70),
    ("Student Center", "Sports Complex", 180),
    ("Campus Canteen", "Sports Complex", 110),
    ("Parking Area", "Sports Complex", 260),
]


@st.cache_resource
def create_campus_graph() -> nx.Graph:
    """Build the undirected campus graph once per Streamlit session."""
    graph = nx.Graph()
    for name, details in LOCATIONS.items():
        graph.add_node(name, **details)
    graph.add_weighted_edges_from(EDGES, weight="distance")
    return graph


def format_distance(distance: float) -> str:
    return f"{distance:.0f} m" if distance < 1000 else f"{distance / 1000:.2f} km"


def estimated_minutes(distance: float) -> int:
    return max(1, round(distance / 80))


def route_rows(graph: nx.Graph, route: Iterable[str]) -> list[dict[str, str]]:
    route_list = list(route)
    rows = []
    for index, location in enumerate(route_list):
        if index == 0:
            segment = "Start here"
        else:
            segment = format_distance(graph[route_list[index - 1]][location]["distance"])
        rows.append({"Step": str(index + 1), "Location": location, "Walk from previous": segment})
    return rows


def draw_graph(graph: nx.Graph, route: list[str]) -> None:
    """Render a lightweight SVG map without an extra visualization dependency."""
    positions = {
        "Main Gate": (70, 300), "Parking Area": (70, 90), "Admin Block": (270, 300),
        "Central Library": (470, 390), "Science Labs": (680, 390), "Lecture Hall": (470, 210),
        "Innovation Hub": (680, 210), "Student Center": (850, 270), "Campus Canteen": (680, 70),
        "Sports Complex": (940, 70),
    }
    route_edges = {frozenset((route[i], route[i + 1])) for i in range(len(route) - 1)}
    svg = ['<svg viewBox="0 0 1040 450" width="100%" role="img" aria-label="Campus location graph">']
    svg.append('<rect width="1040" height="450" rx="22" fill="#f8fafc"/>')
    for start, end in graph.edges:
        x1, y1 = positions[start]
        x2, y2 = positions[end]
        active = frozenset((start, end)) in route_edges
        color = "#12b886" if active else "#cbd5e1"
        width = 6 if active else 3
        svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>')
    for name, (x, y) in positions.items():
        active = name in route
        fill = "#d1fae5" if active else "#ffffff"
        stroke = "#059669" if active else "#94a3b8"
        svg.append(f'<circle cx="{x}" cy="{y}" r="25" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
        svg.append(f'<text x="{x}" y="{y + 48}" text-anchor="middle" font-size="14" font-weight="600" fill="#1e293b">{name}</text>')
    svg.append("</svg>")
    st.markdown("".join(svg), unsafe_allow_html=True)


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
.stApp { background: #f7f9fc; color: #172033; }
[data-testid="stSidebar"] { background: #102a43; }
[data-testid="stSidebar"] * { color: #e8f1f8 !important; }
.hero { padding: 1.3rem 0 1rem; }
.eyebrow { color: #0f9d78; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; font-size: .78rem; }
h1, h2, h3 { font-family: 'Space Grotesk', sans-serif !important; color: #102a43 !important; }
.hero h1 { font-size: 2.65rem; margin: .25rem 0; }
.hero p { color: #627d98; font-size: 1.08rem; margin: 0; }
.metric-card { background: white; border: 1px solid #e6edf4; border-radius: 16px; padding: 1rem 1.1rem; box-shadow: 0 4px 18px rgba(16,42,67,.04); }
.metric-label { color: #829ab1; font-size: .78rem; text-transform: uppercase; letter-spacing: .06em; font-weight: 700; }
.metric-value { color: #102a43; font-size: 1.55rem; font-weight: 700; margin-top: .2rem; }
.route-banner { background: linear-gradient(120deg, #102a43, #1d4e89); color: white; border-radius: 18px; padding: 1.2rem 1.35rem; margin: .8rem 0 1.1rem; }
.route-banner strong { color: #7ff0c8; }
.section-note { color: #627d98; font-size: .92rem; }
div[data-testid="stButton"] button { border-radius: 10px; font-weight: 700; }
</style>
""", unsafe_allow_html=True)


graph = create_campus_graph()
locations = list(graph.nodes)

with st.sidebar:
    st.markdown("## 🧭 Campus PathFinder")
    st.caption("Smart campus navigation system")
    st.divider()
    st.markdown("### Plan a route")
    source = st.selectbox("Starting location", locations, index=0)
    destination_options = [location for location in locations if location != source]
    destination = st.selectbox("Destination", destination_options, index=destination_options.index("Central Library") if "Central Library" in destination_options else 0)
    st.divider()
    st.markdown("### How it works")
    st.caption("The campus is modeled as a weighted graph. Dijkstra's algorithm evaluates every connected path and returns the shortest walking route.")
    st.markdown("**Walking speed:** ~80 m/min")

try:
    shortest_route = nx.shortest_path(graph, source=source, target=destination, weight="distance")
    total_distance = nx.shortest_path_length(graph, source=source, target=destination, weight="distance")
except nx.NetworkXNoPath:
    shortest_route = []
    total_distance = 0

st.markdown('<div class="hero"><div class="eyebrow">Connected campus • intelligent routing</div><h1>Find your way around campus.</h1><p>Choose two locations and get the shortest walking route in seconds.</p></div>', unsafe_allow_html=True)

metric_columns = st.columns(4)
metrics = [
    ("Campus locations", f"{graph.number_of_nodes()}"),
    ("Walking paths", f"{graph.number_of_edges()}"),
    ("Route distance", format_distance(total_distance)),
    ("Est. walking time", f"{estimated_minutes(total_distance)} min"),
]
for column, (label, value) in zip(metric_columns, metrics):
    with column:
        st.markdown(f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{value}</div></div>', unsafe_allow_html=True)

st.markdown("## Your shortest route")
if shortest_route:
    st.markdown(f'<div class="route-banner">Walk from <strong>{source}</strong> to <strong>{destination}</strong> via {len(shortest_route) - 2 if len(shortest_route) > 2 else 0} intermediate location(s).</div>', unsafe_allow_html=True)
    map_column, detail_column = st.columns([1.55, 1])
    with map_column:
        draw_graph(graph, shortest_route)
        st.caption("Green lines and nodes show the calculated shortest route.")
    with detail_column:
        st.markdown("### Turn-by-turn overview")
        st.dataframe(route_rows(graph, shortest_route), hide_index=True, use_container_width=True)
        st.success(f"Total: {format_distance(total_distance)} • approximately {estimated_minutes(total_distance)} minutes")
else:
    st.warning("No walking path is available between these locations.")

st.divider()
explore_column, details_column = st.columns([1, 1])
with explore_column:
    st.markdown("## Explore locations")
    selected_location = st.selectbox("Select a location to learn more", locations, key="explore_location")
    selected = LOCATIONS[selected_location]
    st.markdown(f"### {selected['icon']} {selected_location}")
    st.caption(f"{selected['category']} · {selected['description']}")
    neighbors = sorted(graph.neighbors(selected_location), key=lambda item: graph[selected_location][item]["distance"])
    st.markdown("**Directly connected locations**")
    for neighbor in neighbors:
        distance = graph[selected_location][neighbor]["distance"]
        st.markdown(f"- {LOCATIONS[neighbor]['icon']} **{neighbor}** — {format_distance(distance)}")

with details_column:
    st.markdown("## Campus network")
    st.markdown('<p class="section-note">Every node is a campus destination. Every edge is a walkable path with distance as its weight.</p>', unsafe_allow_html=True)
    category_counts: dict[str, int] = {}
    for details in LOCATIONS.values():
        category_counts[details["category"]] = category_counts.get(details["category"], 0) + 1
    for category, count in sorted(category_counts.items()):
        st.markdown(f"**{category}** <span style='color:#829ab1'>· {count} location{'s' if count != 1 else ''}</span>", unsafe_allow_html=True)
    st.info("Tip: Try changing either selector in the sidebar to compare routes across campus.")
