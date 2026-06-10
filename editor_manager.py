import pygame
import sys
import math
from nivel_manager import Nivel

# Abre y ejecuta el editor de mapas; lo llama main.py cuando el usuario elige EDITAR.
def editor(nombre_mapa):
    pygame.init()
    nivel = Nivel(nombre_mapa)
    ancho_juego = nivel.ancho * nivel.tile_size
    alto_juego = nivel.alto * nivel.tile_size
    panel_w = 620

    ancho_ventana = max(ancho_juego + panel_w, 1280)
    alto_ventana = max(alto_juego, 768)
    pantalla = pygame.display.set_mode((ancho_ventana, alto_ventana))
    pygame.display.set_caption(f"Editor: {nombre_mapa}")
    
    reloj = pygame.time.Clock()
    fuente = pygame.font.SysFont("Courier New", 18, bold=True)
    fuente_pequena = pygame.font.SysFont("Courier New", 13, bold=True)
    fuente_titulo = pygame.font.SysFont("Courier New", 28, bold=True)
    
    # muros_adicionales será una lista de diccionarios: {'pos': (gx, gy), 'sprite': 'nombre.png'}
    muros_adicionales = []
    nivel.estado_edit = True # Flag para que el nivel muestre todo en editor
    lista_opciones = nivel.nombres_sprites_disponibles
    indice_sprite = 0
    sprite_actual = lista_opciones[indice_sprite]
    columnas_objetos = 2

    def cambiar_sprite(delta):
        nonlocal indice_sprite, sprite_actual
        total = len(lista_opciones)
        if total == 0:
            return
        indice_sprite = (indice_sprite + delta) % total
        sprite_actual = lista_opciones[indice_sprite]

    def obtener_posicion_lista(indice):
        filas = math.ceil(len(lista_opciones) / columnas_objetos) if lista_opciones else 0
        col = indice // filas if filas else 0
        fila = indice % filas if filas else 0
        return col, fila, filas

    while True:
        pantalla.fill((50, 50, 50))
        
        # Dibujar el nivel base y muros ya puestos
        nivel.dibujar(pantalla, llaves_restantes=nivel.llavesInitial, portal_abierto=True, muros_extra=muros_adicionales)

        # Panel lateral
        x_panel = ancho_ventana - panel_w
        if x_panel > ancho_juego:
            pygame.draw.rect(pantalla, (50, 50, 50), (ancho_juego, 0, x_panel - ancho_juego, alto_ventana))
        alto_panel = alto_ventana
        sombra_panel = pygame.Surface((panel_w, alto_panel), pygame.SRCALPHA)
        sombra_panel.fill((0, 0, 0, 120))
        pantalla.blit(sombra_panel, (x_panel + 6, 6))
        pygame.draw.rect(pantalla, (20, 10, 5), (x_panel, 0, panel_w, alto_panel))
        pygame.draw.rect(pantalla, (140, 100, 20), (x_panel, 0, panel_w, alto_panel), 4)
        pygame.draw.rect(pantalla, (28, 14, 4), (x_panel + 10, 10, panel_w - 20, alto_panel - 20), border_radius=6)
        pygame.draw.rect(pantalla, (100, 70, 10), (x_panel + 10, 10, panel_w - 20, alto_panel - 20), 2, border_radius=6)
        
        # Título y Sprite seleccionado
        titulo_linea1 = fuente_titulo.render("PALETA", True, (200, 50, 10))
        titulo_linea1_s = fuente_titulo.render("PALETA", True, (80, 10, 0))
        titulo_linea2 = fuente.render("DE OBJETOS", True, (140, 100, 20))
        titulo_linea2_s = fuente.render("DE OBJETOS", True, (60, 40, 0))
        pantalla.blit(titulo_linea1_s, (x_panel + 22, 18))
        pantalla.blit(titulo_linea1, (x_panel + 20, 16))
        pantalla.blit(titulo_linea2_s, (x_panel + 22, 50))
        pantalla.blit(titulo_linea2, (x_panel + 20, 48))

        pygame.draw.line(pantalla, (120, 80, 15), (x_panel + 18, 82), (x_panel + panel_w - 18, 82), 2)
        
        # Mostrar el sprite que tenemos seleccionado actualmente (Más grande)
        preview_rect = pygame.Rect(x_panel + 190, 95, 240, 120)
        pygame.draw.rect(pantalla, (0, 0, 0), preview_rect.move(3, 3), border_radius=6)
        pygame.draw.rect(pantalla, (20, 10, 5), preview_rect, border_radius=6)
        pygame.draw.rect(pantalla, (140, 100, 20), preview_rect, 2, border_radius=6)
        if sprite_actual in nivel.cache_sprites_editor:
            img_original = nivel.cache_sprites_editor[sprite_actual]
            img_preview_grande = pygame.transform.scale(img_original, (84, 84))
            pantalla.blit(img_preview_grande, (x_panel + 268, 113))
        elif sprite_actual == "KEY":
            pygame.draw.circle(pantalla, (255, 255, 0), (x_panel + 310, 155), 34)
        elif sprite_actual == "PORTAL":
            pygame.draw.rect(pantalla, (0, 255, 255), (x_panel + 266, 120, 80, 80), 4)

        txt_sprite_sel = fuente_pequena.render("SELECCION ACTUAL", True, (160, 110, 60))
        pantalla.blit(txt_sprite_sel, (x_panel + 268, 222))

        # Lista de sprites para elegir (clicable)
        y_offset = 245
        espaciado_y = 30
        filas = math.ceil(len(lista_opciones) / columnas_objetos) if lista_opciones else 0
        columna_anchura = (panel_w - 30) // columnas_objetos
        for i, nombre in enumerate(lista_opciones):
            es_sel = i == indice_sprite
            color = (230, 150, 50) if es_sel else (160, 110, 60)
            txt_label = nombre.split('.')[0]
            # Si el texto es muy largo, lo recortamos mas
            if len(txt_label) > 19: txt_label = txt_label[:16] + "..."
            txt = fuente_pequena.render(txt_label, True, color)
            txt_s = fuente_pequena.render(txt_label, True, (0, 0, 0))

            col, fila, _ = obtener_posicion_lista(i)
            x_col = x_panel + 15 + col * columna_anchura
            y_item = y_offset + fila * espaciado_y
            
            # Dibujar preview en la lista
            pos_icon = (x_col, y_item)
            row_rect = pygame.Rect(x_col - 5, y_item - 4, columna_anchura - 10, 28)
            if es_sel:
                pulso = abs(math.sin(pygame.time.get_ticks() * 0.008))
                alpha = int(40 + 60 * pulso)
                hl = pygame.Surface((row_rect.width, row_rect.height), pygame.SRCALPHA)
                hl.fill((180, 80, 10, alpha))
                pantalla.blit(hl, row_rect.topleft)
                pygame.draw.rect(pantalla, (200, 100, 20), row_rect, 2)
                flecha = fuente_pequena.render(">>", True, (220, 120, 20))
                pantalla.blit(flecha, (x_col + 3, y_item))
            else:
                pygame.draw.rect(pantalla, (36, 18, 6), row_rect, 1)

            if nombre in nivel.cache_sprites_editor:
                p_img = pygame.transform.scale(nivel.cache_sprites_editor[nombre], (24, 24)) # Iconos mas pequeños
                pantalla.blit(p_img, pos_icon)
            elif nombre == "KEY":
                pygame.draw.circle(pantalla, (255, 255, 0), (pos_icon[0]+12, pos_icon[1]+12), 10)
            elif nombre == "PORTAL":
                pygame.draw.rect(pantalla, (0, 255, 255), (pos_icon[0]+2, pos_icon[1]+2, 20, 20), 2)
            
            texto_x = x_col + 34
            pantalla.blit(txt_s, (texto_x + 2, y_item + 5))
            pantalla.blit(txt, (texto_x, y_item + 3))

        # Controles (compactos para dejar mas visible la lista)
        y_controles_bg = alto_panel - 100
        pygame.draw.rect(pantalla, (20, 10, 5), (x_panel, y_controles_bg, panel_w, 100))
        pygame.draw.line(pantalla, (140, 100, 20), (x_panel + 10, y_controles_bg), (x_panel + panel_w - 10, y_controles_bg), 2)

        y_controles = y_controles_bg + 15
        txt_controles = fuente.render("CLICK IZQ: PONER / CLICK DER: BORRAR", True, (230, 150, 50))
        pantalla.blit(txt_controles, (x_panel + 15, y_controles))
        txt_info2 = fuente_pequena.render("RUEDA / ARRIBA-ABAJO: ELEGIR SPRITE", True, (160, 110, 60))
        pantalla.blit(txt_info2, (x_panel + 15, y_controles + 25))
        txt_save = fuente.render("ENTER: JUGAR / ESPACIO: SALIR", True, (230, 150, 50))
        pantalla.blit(txt_save, (x_panel + 15, y_controles + 50))

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_SPACE:
                    return None
                if evento.key == pygame.K_RETURN:
                    return muros_adicionales, list(nivel.muros_borrados)
                if evento.key == pygame.K_UP:
                    cambiar_sprite(-1)
                elif evento.key == pygame.K_DOWN:
                    cambiar_sprite(1)

            if evento.type == pygame.MOUSEWHEEL:
                if evento.y > 0:
                    cambiar_sprite(-1)
                elif evento.y < 0:
                    cambiar_sprite(1)
            
            if evento.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()

                if evento.button == 4:
                    cambiar_sprite(-1)
                    continue
                elif evento.button == 5:
                    cambiar_sprite(1)
                    continue
                
                # Si clic en el área del juego: Poner/Quitar muro u objeto
                if mx < ancho_juego:
                    gx, gy = nivel.pixeles_a_grid(mx, my)
                    
                    if evento.button == 1: # Click Izquierdo: Poner
                        # Primero quitar lo que haya en esa celda para no encimar
                        for m in muros_adicionales[:]:
                            if m['pos'] == (gx, gy):
                                muros_adicionales.remove(m)
                        
                        muros_adicionales.append({'pos': (gx, gy), 'sprite': sprite_actual})
                    
                    elif evento.button == 3: # Click Derecho: Borrar Todo (Base o Extra)
                        # 1. Intentar borrar del mapa base
                        if nivel.borrar_muro(gx, gy):
                            pass
                        # 2. Intentar borrar de los añadidos
                        for m in muros_adicionales[:]:
                            if m['pos'] == (gx, gy):
                                muros_adicionales.remove(m)
                
            # Si clic en el panel lateral: Elegir de la lista
                elif mx > x_panel:
                    # Detectar qué opción de la lista se pulsó
                    if my >= y_offset:
                        rel_x = mx - (x_panel + 15)
                        rel_y = my - y_offset
                        col_click = rel_x // columna_anchura
                        fila_click = rel_y // espaciado_y
                        if 0 <= col_click < columnas_objetos and 0 <= fila_click < filas:
                            idx_click = int(col_click * filas + fila_click)
                            if 0 <= idx_click < len(lista_opciones):
                                indice_sprite = idx_click
                                sprite_actual = lista_opciones[indice_sprite]

        pygame.display.flip()
        reloj.tick(60)

        pygame.display.flip()
        reloj.tick(60)
