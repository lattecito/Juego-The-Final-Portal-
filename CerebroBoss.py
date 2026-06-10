import heapq
import random

# Devuelve vecinos validos de una celda; la usan DFS, Dijkstra y A*.
def obtener_vecinos(pos, ancho, alto, muros):
    x, y = pos
    vecinos = []
    for dx, dy in [(0, -1), (-1, 0), (0, 1), (1, 0)]:
        nx, ny = x + dx, y + dy
        if 0 <= nx < ancho and 0 <= ny < alto:
            if (nx, ny) not in muros:
                vecinos.append((nx, ny))
    return vecinos

# Reconstruye el camino desde padres; la usan DFS, Dijkstra y A* al llegar al objetivo.
def reconstruir_camino(padres, inicio, fin):
    camino = []
    actual = fin
    if fin not in padres: return []
    while actual is not None:
        camino.append(actual)
        actual = padres[actual]
    return camino[::-1]

# Busca una ruta en profundidad; la usa Boss.actualizar_camino() en Personajes.py.
def busqueda_dfs(inicio, fin, ancho, alto, muros):
    pila = [(inicio, [inicio])]  # (posicion_actual, camino_hasta_aqui)
    visitados = set()

    while pila:
        actual, camino = pila.pop()

        if actual == fin:
            return camino

        if actual in visitados:
            continue
        visitados.add(actual)

        vecinos = obtener_vecinos(actual, ancho, alto, muros)
        for vecino in reversed(vecinos):
            if vecino not in visitados:
                pila.append((vecino, camino + [vecino]))
    return []

# Busca la ruta mas corta por costo uniforme; la usa Boss.actualizar_camino() en Personajes.py.
def busqueda_dijkstra(inicio, fin, ancho, alto, muros):
    cola_prioridad = [(0, inicio)]
    distancias = {inicio: 0}
    padres = {inicio: None}
    
    while cola_prioridad:
        dist_actual, actual = heapq.heappop(cola_prioridad)
        if actual == fin:
            return reconstruir_camino(padres, inicio, fin)
        
        for vecino in obtener_vecinos(actual, ancho, alto, muros):
            nueva_dist = dist_actual + 1
            if vecino not in distancias or nueva_dist < distancias[vecino]:
                distancias[vecino] = nueva_dist
                padres[vecino] = actual
                heapq.heappush(cola_prioridad, (nueva_dist, vecino))
    return []

# Busca la ruta mas corta con heuristica Manhattan; la usa Boss.actualizar_camino() en Personajes.py.
def busqueda_astar(inicio, fin, ancho, alto, muros):
    def heuristica(a, b):
        return abs(a[0] - b[0]) + abs(a[1] - b[1])
    
    cola_prioridad = [(0, inicio)]
    g_score = {inicio: 0}
    padres = {inicio: None}
    
    while cola_prioridad:
        _, actual = heapq.heappop(cola_prioridad)
        if actual == fin:
            return reconstruir_camino(padres, inicio, fin)
            
        for vecino in obtener_vecinos(actual, ancho, alto, muros):
            tentativo_g = g_score[actual] + 1
            if vecino not in g_score or tentativo_g < g_score[vecino]:
                g_score[vecino] = tentativo_g
                f_score = tentativo_g + heuristica(vecino, fin)
                padres[vecino] = actual
                heapq.heappush(cola_prioridad, (f_score, vecino))
    return []