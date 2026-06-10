import pygame
import time
from CerebroBoss import busqueda_dfs, busqueda_dijkstra, busqueda_astar

# Divide un spritesheet en animaciones; la usan Jugador, Enemigo y Boss al cargar sprites.
def obtener_animaciones(ruta, columnas, filas, tile_size):
    """Divide un spritesheet en una lista de listas (una por cada fila)."""
    try:
        sheet = pygame.image.load(ruta).convert_alpha()
        ancho_frame = sheet.get_width() // columnas
        alto_frame = sheet.get_height() // filas
        animaciones = []
        for f in range(filas):
            fila_frames = []
            for c in range(columnas):
                rect = pygame.Rect(c * ancho_frame, f * alto_frame, ancho_frame, alto_frame)
                cuadro = sheet.subsurface(rect)
                cuadro = pygame.transform.scale(cuadro, (tile_size, tile_size))
                fila_frames.append(cuadro)
            animaciones.append(fila_frames)
        return animaciones
    except Exception as e:
        print(f"Error cargando {ruta}: {e}")
        return []

    # Divide un spritesheet en frames lineales; la usa Enemigo al cargar sus animaciones.
def cortar_spritesheet(ruta, columnas, filas, tile_size):
    """Mantenemos esta funcion para compatibilidad con Enemigo basico."""
    try:
        sheet = pygame.image.load(ruta).convert_alpha()
        ancho_frame = sheet.get_width() // columnas
        alto_frame = sheet.get_height() // filas
        frames = []
        for f in range(filas):
            for c in range(columnas):
                rect = pygame.Rect(c * ancho_frame, f * alto_frame, ancho_frame, alto_frame)
                cuadro = sheet.subsurface(rect)
                cuadro = pygame.transform.scale(cuadro, (tile_size, tile_size))
                frames.append(cuadro)
        return frames
    except Exception as e:
        print(f"Error cargando {ruta}: {e}")
        return []

class Jugador:
        # Inicializa al jugador con sus animaciones; lo crea main.py al empezar la partida.
    def __init__(self, start_pos, tile_size):
        self.grid_pos = list(start_pos)
        self.tile_size = tile_size
        ruta_base = "sprites/player/"
        self.animaciones = obtener_animaciones(ruta_base + "Character_Walk.png", 4, 4, tile_size)
        self.direccion = 0 # 0:Down, 1:Left, 2:Right, 3:Up
        self.frame_index = 0
        self.ultima_act = time.time()
        self.ultimo_mov = 0

    # Mueve al jugador por la grilla; la llama main.py con las teclas de direccion.
    def mover(self, dx, dy, ancho, alto, muros):
        nx, ny = self.grid_pos[0] + dx, self.grid_pos[1] + dy
        if 0 <= nx < ancho and 0 <= ny < alto and (nx, ny) not in muros:
            self.grid_pos = [nx, ny]
            self.ultimo_mov = time.time()
            if dx > 0: self.direccion = 1 # Right
            elif dx < 0: self.direccion = 0 # Left
            elif dy > 0: self.direccion = 3 # Down
            elif dy < 0: self.direccion = 2 # Up

    # Dibuja al jugador en pantalla; la llama main.py en cada frame.
    def dibujar(self, pantalla):
        ahora = time.time()
        moviendo = ahora - self.ultimo_mov < 0.2
        if ahora - self.ultima_act > 0.1:
            if moviendo:
                self.frame_index = (self.frame_index + 1) % 4
            else:
                self.frame_index = 0
            self.ultima_act = ahora

        if self.animaciones and self.direccion < len(self.animaciones):
            img = self.animaciones[self.direccion][self.frame_index]
            pantalla.blit(img, (self.grid_pos[0]*self.tile_size, self.grid_pos[1]*self.tile_size))

class Enemigo:
    # Inicializa al enemigo base; lo usa Boss por herencia y lo crea main.py.
    def __init__(self, start_pos, tile_size, algoritmo):
        self.grid_pos = list(start_pos)
        self.tile_size = tile_size
        self.algoritmo = algoritmo
        self.camino = []
        self.mirando_derecha = True
        ruta_base = "sprites/ogros/PNG/Orc1/With_shadow/"
        self.frames_idle = cortar_spritesheet(ruta_base + "orc1_idle_with_shadow.png", 2, 2, tile_size)
        self.frames_walk = cortar_spritesheet(ruta_base + "orc1_walk_with_shadow.png", 3, 2, tile_size)
        self.anim_actual = self.frames_idle
        self.frame_index = 0
        self.ultima_act = time.time()

    # Calcula el camino al jugador; la llama main.py despues de cada movimiento del jugador.
    def actualizar_camino(self, jugador_pos, ancho, alto, muros):
        inicio = tuple(self.grid_pos)
        fin = tuple(jugador_pos)
        if self.algoritmo == "DFS":
            self.camino = busqueda_dfs(inicio, fin, ancho, alto, muros)
        elif self.algoritmo == "Dijkstra":
            self.camino = busqueda_dijkstra(inicio, fin, ancho, alto, muros)
        elif self.algoritmo == "A*":
            self.camino = busqueda_astar(inicio, fin, ancho, alto, muros)

    # Avanza una casilla siguiendo el camino calculado; la llama main.py cada cierto tiempo.
    def mover(self):
        if len(self.camino) > 1:
            nueva_pos = self.camino[1]
            if nueva_pos[0] > self.grid_pos[0]: self.mirando_derecha = True
            elif nueva_pos[0] < self.grid_pos[0]: self.mirando_derecha = False
            self.grid_pos = list(nueva_pos)
            self.camino.pop(0)

    # Dibuja al enemigo base; la llama main.py en cada frame.
    def dibujar(self, pantalla):
        ahora = time.time()
        if ahora - self.ultima_act > 0.1:
            self.frame_index = (self.frame_index + 1) % len(self.anim_actual)
            self.ultima_act = ahora
        if self.anim_actual and self.frame_index < len(self.anim_actual):
            img = self.anim_actual[self.frame_index]
            if not self.mirando_derecha:
                img = pygame.transform.flip(img, True, False)
            pantalla.blit(img, (self.grid_pos[0]*self.tile_size, self.grid_pos[1]*self.tile_size))

class Boss(Enemigo):
    def __init__(self, start_pos, tile_size, algoritmo):
        super().__init__(start_pos, tile_size, algoritmo)
        ruta_base = "sprites/boss/"
        self.animaciones = obtener_animaciones(ruta_base + "Skeleton.png", 4, 4, tile_size)
        self.direccion = 0
        self.frame_index = 0
        self.ultima_act = time.time()
        self.moviendo = False
        self.pos_anterior = None  # <-- nuevo

    def actualizar_camino(self, jugador_pos, ancho, alto, muros):
        inicio = tuple(self.grid_pos)
        fin = tuple(jugador_pos)

        # Bloquea la posicion anterior para evitar que vuelva atras
        muros_temp = set(muros)
        if self.pos_anterior and self.pos_anterior != fin:
            muros_temp.add(self.pos_anterior)

        if self.algoritmo == "DFS":
            self.camino = busqueda_dfs(inicio, fin, ancho, alto, muros_temp)
        elif self.algoritmo == "Dijkstra":
            self.camino = busqueda_dijkstra(inicio, fin, ancho, alto, muros_temp)
        elif self.algoritmo == "A*":
            self.camino = busqueda_astar(inicio, fin, ancho, alto, muros_temp)

    def mover(self):
        if len(self.camino) > 1:
            pos_actual = self.grid_pos
            nueva_pos = self.camino[1]
            dx = nueva_pos[0] - pos_actual[0]
            dy = nueva_pos[1] - pos_actual[1]

            if dx > 0: self.direccion = 2
            elif dx < 0: self.direccion = 1
            elif dy > 0: self.direccion = 0
            elif dy < 0: self.direccion = 3

            self.pos_anterior = tuple(self.grid_pos)  # <-- guarda antes de moverse
            self.grid_pos = list(nueva_pos)
            self.camino.pop(0)
            self.moviendo = True
        else:
            self.moviendo = False

    # Dibuja al boss con animacion por direccion; la llama main.py en cada frame.
    def dibujar(self, pantalla):
        ahora = time.time()
        if ahora - self.ultima_act > 0.15:
            if self.moviendo:
                self.frame_index = (self.frame_index + 1) % 4
            else:
                self.frame_index = 0
            self.ultima_act = ahora

        if self.animaciones and self.direccion < len(self.animaciones):
            img = self.animaciones[self.direccion][self.frame_index]
            pantalla.blit(img, (self.grid_pos[0]*self.tile_size, self.grid_pos[1]*self.tile_size))
        else:
            pygame.draw.rect(pantalla, (255, 0, 0), (self.grid_pos[0]*self.tile_size, self.grid_pos[1]*self.tile_size, self.tile_size, self.tile_size))
