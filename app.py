import streamlit as st
import numpy as np
from collections import deque
import time
import re
import heapq

st.set_page_config(page_title="Laberinto BFS, DFS y A*", layout="centered")

# ---------------- BFS ----------------
def solve_maze_bfs(maze, start, end):
    start_time = time.time()
    queue = deque([(start, [start])])
    visited = {start}

    while queue:
        (r, c), path = queue.popleft()

        if (r, c) == end:
            return path, (time.time() - start_time)

        for dr, dc in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            nr, nc = r + dr, c + dc

            if 0 <= nr < maze.shape[0] and 0 <= nc < maze.shape[1]:
                if maze[nr, nc] != 1 and (nr, nc) not in visited:
                    visited.add((nr, nc))
                    queue.append(((nr, nc), path + [(nr, nc)]))

    return None, 0


# ---------------- DFS ----------------
def solve_maze_dfs(maze, start, end):
    start_time = time.time()
    stack = [(start, [start])]
    visited = {start}

    while stack:
        (r, c), path = stack.pop()

        if (r, c) == end:
            return path, (time.time() - start_time)

        for dr, dc in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            nr, nc = r + dr, c + dc

            if 0 <= nr < maze.shape[0] and 0 <= nc < maze.shape[1]:
                if maze[nr, nc] != 1 and (nr, nc) not in visited:
                    visited.add((nr, nc))
                    stack.append(((nr, nc), path + [(nr, nc)]))

    return None, 0


# ---------------- A* (A Estrella) ----------------
def heuristic(a, b):
    # Distancia de Manhattan correcta
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def solve_maze_astar(maze, start, end):
    start_time = time.time()

    open_set = []
    import itertools
    counter = itertools.count()  # Contador para desempatar prioridades y evitar errores de comparación
    
    # Push initial: (prioridad=0, contador, nodo_actual, camino)
    heapq.heappush(open_set, (0, next(counter), start, [start]))

    g_cost = {start: 0}

    while open_set:
        _, _, current, path = heapq.heappop(open_set)

        if current == end:
            return path, (time.time() - start_time)

        r, c = current

        for dr, dc in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
            nr, nc = r + dr, c + dc
            neighbor = (nr, nc)

            if 0 <= nr < maze.shape[0] and 0 <= nc < maze.shape[1]:
                if maze[nr, nc] != 1:

                    new_cost = g_cost[current] + 1

                    if neighbor not in g_cost or new_cost < g_cost[neighbor]:
                        g_cost[neighbor] = new_cost
                        priority = new_cost + heuristic(neighbor, end)

                        heapq.heappush(open_set, (priority, next(counter), neighbor, path + [neighbor]))

    return None, 0


# ---------------- Render ----------------
def render_maze(maze, path, start, end):
    maze_str = ""

    for r in range(maze.shape[0]):
        fila = ""
        for c in range(maze.shape[1]):
            if (r, c) == start:
                fila += "🚀"
            elif (r, c) == end:
                fila += "🏁"
            elif path and (r, c) in path:
                fila += "🔹"
            elif maze[r, c] == 1:
                fila += "⬛"
            else:
                fila += "⬜"
        maze_str += fila + "\n"

    st.text(maze_str)


# ---------------- UI ----------------
st.title("Visualizador de Laberintos (BFS, DFS y A*)")

st.sidebar.header("OPCIONES DE LA APP")

archivo = st.sidebar.file_uploader(
    "Carga el laberinto\n1=pared, 0=camino, 2=inicio, 3=final",
    type=["txt"]
)

algoritmo = st.sidebar.selectbox(
    "Selecciona algoritmo",
    ["BFS", "DFS", "A*"]
)

resolver = st.sidebar.button("Resolver Laberinto")


# ---------------- Lógica ----------------
if archivo:
    content = archivo.read().decode("utf-8")
    lines = content.strip().split("\n")

    maze_data = []
    for line in lines:
        row = [int(d) for d in re.findall(r"\d", line)]
        if row:
            maze_data.append(row)

    if not maze_data:
        st.error("El archivo no contiene datos válidos.")
        st.stop()

    maze_np = np.array(maze_data)

    # Buscar inicio (2) y fin (3)
    p2 = np.where(maze_np == 2)
    p3 = np.where(maze_np == 3)

    if p2[0].size > 0 and p3[0].size > 0:
        start = (p2[0][0], p2[1][0])
        end = (p3[0][0], p3[1][0])

        st.subheader("Laberinto cargado")
        render_maze(maze_np, None, start, end)

        if resolver:
            if algoritmo == "BFS":
                ruta, tiempo = solve_maze_bfs(maze_np, start, end)

            elif algoritmo == "DFS":
                ruta, tiempo = solve_maze_dfs(maze_np, start, end)

            elif algoritmo == "A*":
                ruta, tiempo = solve_maze_astar(maze_np, start, end)

            if ruta:
                st.success(f"{algoritmo} resuelto en {tiempo:.6f} s | Pasos: {len(ruta)}")
                render_maze(maze_np, ruta, start, end)
            else:
                st.error("No se encontró una ruta válida.")
    else:
        st.warning("El archivo debe contener un 2 (inicio) y un 3 (fin).")
else:
    st.info("Esperando archivo...")