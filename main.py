import pygame
import sys
from nivel_manager import Nivel
from Personajes import Jugador, Enemigo, Boss
from menu_principal import MenuPrincipal
from editor_manager import editor

ANCHO_VENTANA = 1280
ALTO_VENTANA = 768

# Dibuja la niebla de vision del juego; la usa renderizar_juego_base() dentro de jugar().
def dibujar_neblina(pantalla, pos_jugador, pos_enemigo, tile_size):
    # 1. Crear una superficie para la oscuridad con canal Alpha
    ancho, alto = pantalla.get_size()
    filtro = pygame.Surface((ancho, alto), pygame.SRCALPHA)
    filtro.fill((0, 0, 0, 245))  # Oscuridad casi total

    # Calcular centro en píxeles (grid_pos * tile_size + mitad del tile)
    tile_mitad = tile_size // 2
    cx_jug = pos_jugador[0] * tile_size + tile_mitad
    cy_jug = pos_jugador[1] * tile_size + tile_mitad
    
    cx_ene = pos_enemigo[0] * tile_size + tile_mitad
    cy_ene = pos_enemigo[1] * tile_size + tile_mitad

    # 2. Area visible del Jugador
    pygame.draw.circle(filtro, (0, 0, 0, 0), (cx_jug, cy_jug), 96)
    pygame.draw.circle(filtro, (0, 0, 0, 80), (cx_jug, cy_jug), 54)

    # 3. Luz tenue para el Enemigo
    pygame.draw.circle(filtro, (100, 0, 0, 100), (cx_ene, cy_ene), 72)
    pygame.draw.circle(filtro, (0, 0, 0, 0), (cx_ene, cy_ene), 28)

    # 4. Dibujar el filtro sobre la pantalla
    pantalla.blit(filtro, (0, 0))

# Inicia una partida completa; la llama el menu principal desde main.py.
def jugar(nombre_mapa, algoritmo="DFS", muros_extra=None, muros_borrados=None):
    nivel = Nivel(nombre_mapa)
    # Aplicar borrado de muros si vienen del editor
    if muros_borrados:
        for pos in muros_borrados:
            nivel.muros_borrados.add(pos) # Agregamos al set para que no se dibuje
            if pos in nivel.muros:
                nivel.muros.remove(pos) # Eliminamos de colisiones
    
    # Agregar muros del editor a los del nivel
    llaves_extra = []
    portal_nuevo = None

    if muros_extra:
        for item in muros_extra:
            pos = item['pos']
            tipo = item['sprite']
            if tipo == "KEY":
                llaves_extra.append(pos)
            elif tipo == "PORTAL":
                portal_nuevo = pos
            else:
                nivel.muros.append(pos)
    
    ancho_mapa = nivel.ancho * nivel.tile_size
    alto_mapa = nivel.alto * nivel.tile_size
    pantalla = pygame.display.set_mode((ANCHO_VENTANA, ALTO_VENTANA))
    pygame.display.set_caption(f"Jugando: {nombre_mapa}")
    reloj = pygame.time.Clock()
    superficie_juego = pygame.Surface((ancho_mapa, alto_mapa)).convert()

    # 2. Spawns (Convertidos segun tus datos)
    p_grid = nivel.pixeles_a_grid(65, 512)
    e_grid = nivel.pixeles_a_grid(736, 32)
    
    jugador = Jugador(p_grid, nivel.tile_size)
    enemigo = Boss(e_grid, nivel.tile_size, algoritmo)
    
    # Cargar sonidos
    try:
        sonido_llave = pygame.mixer.Sound("recoger-papel.mp3")
        sonido_portal = pygame.mixer.Sound("tumba.mp3")
        if sonido_portal:
            sonido_portal.set_volume(0.3) 
        
        # Música de fondo
        pygame.mixer.music.load("juego.mp3")
        pygame.mixer.music.set_volume(0.4)
        pygame.mixer.music.play(-1) # -1 para que se repita infinitamente
    except Exception as e:
        print(f"No se pudo cargar los sonidos o música: {e}")
        sonido_llave = None
        sonido_portal = None

    llaves_activas = list(nivel.llavesInitial) + llaves_extra
    if portal_nuevo:
        nivel.portal_pos = portal_nuevo
        
    portal_abierto = False
    ultimo_mov_enemigo = pygame.time.get_ticks()

    # Configuración Botón Pausa (Hamburguesa)
    fuente_pausa = pygame.font.SysFont("Courier New", 20, bold=True)
    ancho_btn, alto_btn = 50, 40
    x_btn = (ANCHO_VENTANA // 2) - (ancho_btn // 2)
    y_btn = ALTO_VENTANA - alto_btn - 10
    rect_pausa = pygame.Rect(x_btn, y_btn, ancho_btn, alto_btn)
    
    # Botón Salir al Menú (solo visible en pausa)
    ancho_exit, alto_exit = 180, 40
    rect_exit = pygame.Rect((ANCHO_VENTANA // 2) - (ancho_exit // 2), y_btn - 50, ancho_exit, alto_exit)

    def renderizar_juego_base():
        superficie_juego.fill((30, 30, 30))
        nivel.dibujar(superficie_juego, llaves_activas, portal_abierto, muros_extra)
        jugador.dibujar(superficie_juego)
        enemigo.dibujar(superficie_juego)

        if not pausado:
            dibujar_neblina(superficie_juego, jugador.grid_pos, enemigo.grid_pos, nivel.tile_size)
    
    pausado = False

    while True:
        tiempo = pygame.time.get_ticks()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if rect_pausa.collidepoint(event.pos):
                    pausado = not pausado
                    if pausado:
                        pygame.mixer.music.pause()
                    else:
                        pygame.mixer.music.unpause()
                elif pausado and rect_exit.inflate(18, 12).collidepoint(event.pos):
                    pygame.mixer.music.stop()
                    pausado = False
                    return 
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: 
                    pausado = not pausado
                    if pausado:
                        pygame.mixer.music.pause()
                    else:
                        pygame.mixer.music.unpause()
                
                if not pausado:
                    dx, dy = 0, 0
                    if event.key == pygame.K_UP: dy = -1
                    elif event.key == pygame.K_DOWN: dy = 1
                    elif event.key == pygame.K_LEFT: dx = -1
                    elif event.key == pygame.K_RIGHT: dx = 1
                    
                    if dx != 0 or dy != 0:
                        jugador.mover(dx, dy, nivel.ancho, nivel.alto, nivel.muros)
                        
                        # Recoger llaves
                        pos_actual = tuple(jugador.grid_pos)
                        if pos_actual in llaves_activas:
                            llaves_activas.remove(pos_actual)
                            if sonido_llave:
                                sonido_llave.play()
                            if not llaves_activas:
                                portal_abierto = True
                                if sonido_portal:
                                    sonido_portal.play()
                                print("Todas las llaves recogidas! El portal esta abierto.")
                        
                        # Verificar Portal
                        if portal_abierto and pos_actual == nivel.portal_pos:
                            print("NIVEL COMPLETADO!")
                            pygame.mixer.music.stop()
                            return

                        # Enemigo recalcula camino
                        enemigo.actualizar_camino(jugador.grid_pos, nivel.ancho, nivel.alto, nivel.muros)

        # Movimiento del enemigo (solo si no esta pausado)
        if not pausado:
            if tiempo - ultimo_mov_enemigo > 400:
                enemigo.mover()
                ultimo_mov_enemigo = tiempo

        # Dibujar mundo a tamaño real del mapa y escalarlo a la ventana
        renderizar_juego_base()
        mundo_escalado = pygame.transform.smoothscale(superficie_juego, (ANCHO_VENTANA, ALTO_VENTANA))
        pantalla.blit(mundo_escalado, (0, 0))

        # Dibujar Botón de Pausa (Estilo tres líneas / Hamburguesa)
        # Sombra
        pygame.draw.rect(pantalla, (0, 0, 0), (x_btn + 2, y_btn + 2, ancho_btn, alto_btn), border_radius=4)
        # Fondo
        color_btn = (180, 80, 10) if pausado else (20, 10, 5)
        pygame.draw.rect(pantalla, color_btn, rect_pausa, border_radius=4)
        # Borde
        pygame.draw.rect(pantalla, (140, 100, 20), rect_pausa, 2, border_radius=4)
        
        # Dibujar las 3 líneas (Icono Hamburguesa)
        line_color = (230, 150, 50)
        for i in range(3):
            lx = x_btn + 10
            ly = y_btn + 10 + (i * 10)
            pygame.draw.line(pantalla, line_color, (lx, ly), (x_btn + ancho_btn - 10, ly), 3)

        # Filtro oscuro y opciones si está en pausa
        if pausado:
            overlay = pygame.Surface((ANCHO_VENTANA, ALTO_VENTANA), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 120))
            pantalla.blit(overlay, (0, 0))
            
            # Boton Salir al Menu estilo principal
            rect_exit_grande = rect_exit.inflate(18, 12)
            pygame.draw.rect(pantalla, (0, 0, 0), (rect_exit_grande.x + 3, rect_exit_grande.y + 3, rect_exit_grande.width, rect_exit_grande.height), border_radius=4)
            pygame.draw.rect(pantalla, (20, 10, 5), rect_exit_grande, border_radius=4)
            pygame.draw.rect(pantalla, (140, 100, 20), rect_exit_grande, 2, border_radius=4)
            
            txt_exit = fuente_pausa.render("MENU PRINCIPAL", True, (230, 150, 50))
            pantalla.blit(txt_exit, (rect_exit_grande.x + (rect_exit_grande.width // 2 - txt_exit.get_width() // 2), rect_exit_grande.y + 9))

        # Colision con enemigo (Muerte)
        if not pausado and tuple(jugador.grid_pos) == tuple(enemigo.grid_pos):
            print("Capturado!")
            jugador.grid_pos = list(p_grid)
            enemigo.grid_pos = list(e_grid)
            llaves_activas = list(nivel.llavesInitial) + llaves_extra
            portal_abierto = False

        pygame.display.flip()
        reloj.tick(60)

        pygame.display.flip()
        reloj.tick(60)

# Marcador de compatibilidad para editor; no se usa en el flujo actual.
def editor_stub(nombre_mapa):
    pass


if __name__ == "__main__":
    pygame.init()
    # Tamaño de ventana del menu principal
    ANCHO_VENTANA, ALTO_VENTANA = 1280, 768
    pantalla_inicial = pygame.display.set_mode((ANCHO_VENTANA, ALTO_VENTANA))
    pygame.display.set_caption("Menu Principal")
    menu = MenuPrincipal(pantalla_inicial)
    reloj = pygame.time.Clock()

    while True:
        menu.dibujar()
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            accion, mapa, algo = menu.manejar_eventos(evento)
            if accion == "JUGAR":
                jugar(mapa, algo)
                # Al volver del juego, restauramos la ventana al tamaño estandar
                pantalla_inicial = pygame.display.set_mode((ANCHO_VENTANA, ALTO_VENTANA))
                pygame.display.set_caption("Menu Principal")
                menu.pantalla = pantalla_inicial
            elif accion == "EDITAR":
                editando = True
                while editando:
                    resultado_editor = editor(mapa)
                    if resultado_editor is not None:
                        muros_nuevos, borrados = resultado_editor
                        
                        menu.estado = "MENU_ALGORITMO"
                        menu.algoritmo_sel = 0
                        menu.origen_algoritmo = "EDITOR"
                        
                        seleccionando = True
                        while seleccionando:
                            menu.dibujar()
                            for ev in pygame.event.get():
                                if ev.type == pygame.QUIT:
                                    pygame.quit(); sys.exit()
                                
                                res_accion, res_mapa, res_algo = menu.manejar_eventos(ev)
                                if res_accion == "JUGAR":
                                    jugar(mapa, res_algo, muros_nuevos, borrados)
                                    seleccionando = False
                                    editando = False # Salir de ambos bucles tras jugar
                                elif res_accion == "VOLVER_A_EDICION":
                                    seleccionando = False
                                    # Al ser False, el bucle 'while editando' vuelve a llamar a editor()
                            pygame.display.flip()
                    else:
                        editando = False # Salio del editor (Escape o Space)
                
                # Restauramos la ventana al tamaño estandar al volver al menu
                pantalla_inicial = pygame.display.set_mode((ANCHO_VENTANA, ALTO_VENTANA))
                pygame.display.set_caption("Menu Principal")
                menu.pantalla = pantalla_inicial

        pygame.display.flip()
        reloj.tick(60)