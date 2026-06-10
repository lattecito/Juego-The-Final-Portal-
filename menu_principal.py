import pygame
import os
import math

class MenuPrincipal:
    # Inicializa el menu principal y sus estados; lo crea main.py al arrancar.
    def __init__(self, pantalla):
        self.pantalla = pantalla
        self.ancho = pantalla.get_width()
        self.alto = pantalla.get_height()
        self.reloj_animacion = 0

        # Fuentes pixel art
        self.fuente_titulo_grande = pygame.font.SysFont("Courier New", 52, bold=True)
        self.fuente_titulo_sub    = pygame.font.SysFont("Courier New", 28, bold=True)
        self.fuente_opciones      = pygame.font.SysFont("Courier New", 26, bold=True)
        self.fuente_info          = pygame.font.SysFont("Courier New", 14)

        self.niveles = self.obtener_niveles()
        self.nivel_seleccionado   = 0
        self.nivel_accion_sel     = 0
        self.algoritmo_sel        = 0  # 0: DFS, 1: Dijkstra, 2: A*
        self.estado               = "MENU_PRINCIPAL"
        self.opcion_principal_sel = 0
        self.opcion_config_sel    = 0   
        self.origen_algoritmo     = None
        self._opciones_rects = {}
        self._config_rects = []
        pygame.mixer.init()
        self.musica_activa = True
        try:
            pygame.mixer.music.load("menu.mp3")
            pygame.mixer.music.set_volume(0.6)
            pygame.mixer.music.play(-1)
        except:
            self.musica_activa = False 

        # Sonido de navegacion (pon tu archivo de sonido aqui)
        self.sonido_activo = True
        self.sonido_nav = None
        try:
            self.sonido_nav = pygame.mixer.Sound("button.mp3")  # tu archivo aqui
            self.sonido_nav.set_volume(0.5)
        except:
            self.sonido_nav = None

        # Volumenes (0-10)
        self.vol_musica = 6
        self.vol_sonido = 5

        # Fondo JPG
        self.fondo = pygame.image.load("menujuego.jpg")
        self.fondo = pygame.transform.scale(self.fondo, (self.ancho, self.alto))

        # Panel central
        self.panel_w = 440
        self.panel_h = 380
        self.panel_x = self.ancho // 2 - self.panel_w // 2
        self.panel_y = self.alto // 2 - self.panel_h // 2 + 40

    # ----------------------------------------------------------------
    # Busca los mapas TMX disponibles; la usa __init__.
    def obtener_niveles(self):
        return [f for f in os.listdir('.') if f.endswith('.tmx')]

    # Reproduce el sonido de navegacion; la usa manejar_eventos().
    def _reproducir_nav(self):
        """Reproduce el sonido de cambio de opcion si esta activo."""
        if self.sonido_activo and self.sonido_nav:
            self.sonido_nav.play()

    # Aplica el volumen de musica; la usa manejar_eventos() y la pantalla de configuracion.
    def _aplicar_vol_musica(self):
        pygame.mixer.music.set_volume(self.vol_musica / 10)

    # Aplica el volumen de efectos; la usa manejar_eventos() y la pantalla de configuracion.
    def _aplicar_vol_sonido(self):
        if self.sonido_nav:
            self.sonido_nav.set_volume(self.vol_sonido / 10)

    # --- FONDO ------------------------------------------------------
    # Dibuja el fondo del menu; la usa dibujar().
    def _dibujar_fondo(self):
        self.pantalla.blit(self.fondo, (0, 0))

    # --- PANEL ------------------------------------------------------
    # Dibuja el panel central del menu; la usa dibujar().
    def _dibujar_panel(self):
        px, py, pw, ph = self.panel_x, self.panel_y, self.panel_w, self.panel_h

        sombra = pygame.Surface((pw + 10, ph + 10), pygame.SRCALPHA)
        sombra.fill((0, 0, 0, 140))
        self.pantalla.blit(sombra, (px + 6, py + 6))

        pygame.draw.rect(self.pantalla, (20, 10, 5), (px, py, pw, ph), border_radius=8)
        pygame.draw.rect(self.pantalla, (140, 100, 20), (px, py, pw, ph), 4, border_radius=8)

        margen = 10
        pygame.draw.rect(self.pantalla, (28, 14, 4),
                         (px+margen, py+margen, pw-margen*2, ph-margen*2), border_radius=4)
        pygame.draw.rect(self.pantalla, (100, 70, 10),
                         (px+margen, py+margen, pw-margen*2, ph-margen*2), 2, border_radius=4)

        for cx, cy in [(px+2, py+2), (px+pw-14, py+2),
                        (px+2, py+ph-14), (px+pw-14, py+ph-14)]:
            pygame.draw.rect(self.pantalla, (160, 110, 20), (cx, cy, 12, 12))
            pygame.draw.rect(self.pantalla, (200, 150, 40), (cx+2, cy+2, 8, 8))

    # --- TITULO -----------------------------------------------------
    # Dibuja el titulo principal; la usa dibujar().
    def _dibujar_titulo(self):
        cx = self.ancho // 2
        lineas = [
            (self.fuente_titulo_grande, "THE", (200, 50, 10),  (80, 10, 0)),
            (self.fuente_titulo_grande,    "FINAL",    (200, 50, 10), (80, 10, 0)),
            (self.fuente_titulo_grande, "PORTAL",  (200, 50, 10),  (80, 10, 0)),
        ]
        altura_total = sum(f.size(t)[1] + 4 for f, t, _, _ in lineas)
        y = self.panel_y - altura_total - 14

        for fuente, texto, color, sombra_color in lineas:
            t = fuente.render(texto, True, color)
            s = fuente.render(texto, True, sombra_color)
            self.pantalla.blit(s, (cx - t.get_width()//2 + 3, y + 3))
            self.pantalla.blit(t, (cx - t.get_width()//2, y))
            y += t.get_height() + 4

    # --- OPCIONES GENERICAS -----------------------------------------
    # Dibuja listas de opciones seleccionables; la usa dibujar() para casi todos los menus.
    def _dibujar_opciones(self, opciones, seleccionado, inicio_y=None):
        px, py, pw = self.panel_x, self.panel_y, self.panel_w
        cx = px + pw // 2
        espaciado = 50
        rects_estado = []

        if inicio_y is None:
            total_h = len(opciones) * espaciado
            inicio_y = py + (self.panel_h - total_h) // 2

        for i, opcion in enumerate(opciones):
            y = inicio_y + i * espaciado
            es_sel = (i == seleccionado)
            rect_opcion = pygame.Rect(px + 20, y - 5, pw - 40, 38)
            rects_estado.append((opcion.strip(), rect_opcion, i))

            if es_sel:
                pulso = abs(math.sin(self.reloj_animacion * 0.08))
                alpha = int(50 + 70 * pulso)
                hl = pygame.Surface((pw - 40, 38), pygame.SRCALPHA)
                hl.fill((180, 80, 10, alpha))
                self.pantalla.blit(hl, (px + 20, y - 5))
                pygame.draw.rect(self.pantalla, (200, 100, 20),
                                 (px + 20, y - 5, pw - 40, 38), 2)
                offset = int(4 * math.sin(self.reloj_animacion * 0.1))
                flecha = self.fuente_opciones.render(">>", True, (220, 120, 20))
                self.pantalla.blit(flecha, (px + 24 + offset, y))
                color_texto = (230, 150, 50)
            else:
                color_texto = (160, 110, 60)

            texto = self.fuente_opciones.render(opcion, True, color_texto)
            sombra = self.fuente_opciones.render(opcion, True, (0, 0, 0))
            self.pantalla.blit(sombra, (cx - texto.get_width()//2 + 2, y + 2))
            self.pantalla.blit(texto,  (cx - texto.get_width()//2, y))

        self._opciones_rects[self.estado] = rects_estado

    # --- PANTALLA DE CONFIGURACION -----------------------------------
    # Dibuja la pantalla de configuracion; la usa dibujar().
    def _dibujar_config(self):
        px, py, pw = self.panel_x, self.panel_y, self.panel_w
        cx = px + pw // 2

        # Titulo de seccion
        tit = self.fuente_titulo_sub.render("CONFIGURACION", True, (200, 130, 30))
        tit_s = self.fuente_titulo_sub.render("CONFIGURACION", True, (60, 30, 0))
        self.pantalla.blit(tit_s, (cx - tit.get_width()//2 + 2, py + 20 + 2))
        self.pantalla.blit(tit,   (cx - tit.get_width()//2,     py + 20))

        separador_y = py + 60
        pygame.draw.line(self.pantalla, (120, 80, 15),
                         (px + 20, separador_y), (px + pw - 20, separador_y), 2)

        opciones_config = ["MUSICA", "SONIDO", "VOLVER"]
        inicio_y = py + 80
        espaciado = 80
        rects_config = []

        for i, opcion in enumerate(opciones_config):
            y = inicio_y + i * espaciado
            es_sel = (i == self.opcion_config_sel)
            rect_opcion = pygame.Rect(px + 20, y - 5, pw - 40, 38)
            rects_config.append((opcion, rect_opcion, i))

            # Resaltado
            if es_sel:
                pulso = abs(math.sin(self.reloj_animacion * 0.08))
                alpha = int(50 + 70 * pulso)
                hl = pygame.Surface((pw - 40, 38), pygame.SRCALPHA)
                hl.fill((180, 80, 10, alpha))
                self.pantalla.blit(hl, (px + 20, y - 5))
                pygame.draw.rect(self.pantalla, (200, 100, 20),
                                 (px + 20, y - 5, pw - 40, 38), 2)
                offset = int(4 * math.sin(self.reloj_animacion * 0.1))
                flecha = self.fuente_opciones.render(">>", True, (220, 120, 20))
                self.pantalla.blit(flecha, (px + 24 + offset, y))
                color_label = (230, 150, 50)
            else:
                color_label = (160, 110, 60)

            # Etiqueta
            label = self.fuente_opciones.render(opcion, True, color_label)
            label_s = self.fuente_opciones.render(opcion, True, (0, 0, 0))

            if opcion == "VOLVER":
                self.pantalla.blit(label_s, (cx - label.get_width()//2 + 2, y + 2))
                self.pantalla.blit(label,   (cx - label.get_width()//2, y))
            else:
                # Etiqueta a la izquierda
                self.pantalla.blit(label_s, (px + 30 + 2, y + 2))
                self.pantalla.blit(label,   (px + 30, y))

                # Valor actual (ON/OFF)
                if opcion == "MUSICA":
                    activo = self.musica_activa
                    vol    = self.vol_musica
                else:
                    activo = self.sonido_activo
                    vol    = self.vol_sonido

                estado_txt = "ON" if activo else "OFF"
                color_estado = (80, 200, 80) if activo else (200, 60, 60)
                est = self.fuente_opciones.render(estado_txt, True, color_estado)
                self.pantalla.blit(est, (px + pw - 80, y))

                # Barra de volumen (solo si esta activo)
                barra_y = y + 34
                barra_x = px + 30
                barra_w = pw - 60
                barra_h = 10
                # Fondo barra
                pygame.draw.rect(self.pantalla, (50, 30, 10),
                                 (barra_x, barra_y, barra_w, barra_h), border_radius=4)
                # Relleno
                fill_w = int(barra_w * vol / 10)
                color_barra = (180, 100, 20) if activo else (80, 50, 10)
                if fill_w > 0:
                    pygame.draw.rect(self.pantalla, color_barra,
                                     (barra_x, barra_y, fill_w, barra_h), border_radius=4)
                # Borde barra
                pygame.draw.rect(self.pantalla, (120, 80, 15),
                                 (barra_x, barra_y, barra_w, barra_h), 2, border_radius=4)

                # Indicador de volumen numerico
                vol_label = self.fuente_info.render(f"{vol*10}%", True, (160, 110, 60))
                self.pantalla.blit(vol_label, (barra_x + barra_w + 6, barra_y - 2))

                # Instrucciones si esta seleccionado
                if es_sel:
                    hint = self.fuente_info.render(
                        "[<][>] Volumen   [ENTER] ON/OFF", True, (120, 80, 30))
                    self.pantalla.blit(hint, (cx - hint.get_width()//2, barra_y + 14))

        self._config_rects = rects_config

    # --- FOOTER -----------------------------------------------------
    # Dibuja el pie de pagina del menu; la usa dibujar().
    def _dibujar_footer(self):
        footer_y = self.panel_y + self.panel_h + 8
        l1 = self.fuente_info.render("© 2026  |  VERSION 1.0", True, (120, 80, 30))
        l2 = self.fuente_info.render("[ENTER] Seleccionar    [ESC] Volver", True, (100, 65, 20))
        cx = self.ancho // 2
        self.pantalla.blit(l1, (cx - l1.get_width()//2, footer_y))
        self.pantalla.blit(l2, (cx - l2.get_width()//2, footer_y + 18))

    # --- DIBUJO PRINCIPAL -------------------------------------------
    # Dibuja la pantalla actual del menu; la llama main.py en cada frame.
    def dibujar(self):
        self.reloj_animacion += 1
        self._dibujar_fondo()
        self._dibujar_panel()

        if self.estado == "CONFIGURACION":
            self._dibujar_titulo()
            self._dibujar_config()
        else:
            self._dibujar_titulo()

            if self.estado == "MENU_PRINCIPAL":
                opciones = ["  JUGAR", "  CONFIGURACION", "  SALIR"]
                self._dibujar_opciones(opciones, self.opcion_principal_sel)

            elif self.estado == "MENU_NIVELES":
                if self.niveles:
                    opciones = self.niveles + ["  VOLVER"]
                    self._dibujar_opciones(opciones, self.nivel_seleccionado)
                else:
                    msg = self.fuente_opciones.render("No hay niveles (.tmx)", True, (200, 80, 30))
                    self.pantalla.blit(msg, (self.panel_x + 20, self.panel_y + 80))
                    self._dibujar_opciones(["  VOLVER"], 0)

            elif self.estado == "MENU_ACCION":
                nivel = self.niveles[self.nivel_seleccionado]
                sub = self.fuente_info.render(f">> {nivel}", True, (160, 100, 40))
                cx = self.ancho // 2
                self.pantalla.blit(sub, (cx - sub.get_width()//2, self.panel_y + 18))
                opciones_accion = ["  JUGAR", "  EDITAR MAPA", "  VOLVER"]
                self._dibujar_opciones(opciones_accion, self.nivel_accion_sel,
                                       inicio_y=self.panel_y + 50)

            elif self.estado == "MENU_ALGORITMO":
                sub = self.fuente_info.render("SELECCIONA INTELIGENCIA DEL BOSS", True, (160, 100, 40))
                cx = self.ancho // 2
                self.pantalla.blit(sub, (cx - sub.get_width()//2, self.panel_y + 18))
                
                # Siempre mostramos VOLVER
                opciones_algo = ["  DFS (Basico)", "  Dijkstra (Corto)", "  A* (Inteligente)", "  VOLVER"]
                
                self._dibujar_opciones(opciones_algo, self.algoritmo_sel,
                                       inicio_y=self.panel_y + 50)

        self._dibujar_footer()

    # --- EVENTOS ----------------------------------------------------
    # Maneja teclado y mouse del menu; la llama main.py dentro del bucle principal.
    def manejar_eventos(self, evento):
        if evento.type == pygame.MOUSEBUTTONDOWN:
            if self.estado == "MENU_PRINCIPAL":
                for texto, rect, indice in self._opciones_rects.get(self.estado, []):
                    if rect.collidepoint(evento.pos):
                        self.opcion_principal_sel = indice
                        if indice == 0:
                            self.estado = "MENU_NIVELES"
                            self.nivel_seleccionado = 0
                        elif indice == 1:
                            self.estado = "CONFIGURACION"
                            self.opcion_config_sel = 0
                        else:
                            import sys; pygame.quit(); sys.exit()
                        self._reproducir_nav()
                        return None, None, None

            elif self.estado == "CONFIGURACION":
                for texto, rect, indice in self._config_rects:
                    if rect.collidepoint(evento.pos):
                        self.opcion_config_sel = indice
                        if indice == 0:
                            self.musica_activa = not self.musica_activa
                            if self.musica_activa:
                                pygame.mixer.music.set_volume(self.vol_musica / 10)
                                pygame.mixer.music.unpause()
                            else:
                                pygame.mixer.music.pause()
                        elif indice == 1:
                            self.sonido_activo = not self.sonido_activo
                            self._aplicar_vol_sonido()
                        else:
                            self.estado = "MENU_PRINCIPAL"
                            self.opcion_principal_sel = 1
                        self._reproducir_nav()
                        return None, None, None

            elif self.estado == "MENU_NIVELES":
                for texto, rect, indice in self._opciones_rects.get(self.estado, []):
                    if rect.collidepoint(evento.pos):
                        self.nivel_seleccionado = indice
                        if indice == len(self.niveles):
                            self.estado = "MENU_PRINCIPAL"
                            self.opcion_principal_sel = 0
                        else:
                            self.estado = "MENU_ACCION"
                            self.nivel_accion_sel = 0
                        self._reproducir_nav()
                        return None, None, None

            elif self.estado == "MENU_ACCION":
                for texto, rect, indice in self._opciones_rects.get(self.estado, []):
                    if rect.collidepoint(evento.pos):
                        self.nivel_accion_sel = indice
                        if texto == "VOLVER":
                            self.estado = "MENU_NIVELES"
                            self.nivel_accion_sel = 0
                        elif texto == "JUGAR":
                            self.estado = "MENU_ALGORITMO"
                            self.algoritmo_sel = 0
                        elif texto == "EDITAR MAPA":
                            pygame.mixer.music.stop()
                            return "EDITAR", self.niveles[self.nivel_seleccionado], None
                        self._reproducir_nav()
                        return None, None, None

            elif self.estado == "MENU_ALGORITMO":
                for texto, rect, indice in self._opciones_rects.get(self.estado, []):
                    if rect.collidepoint(evento.pos):
                        self.algoritmo_sel = indice
                        if texto == "VOLVER":
                            if self.nivel_accion_sel == 1:
                                return "VOLVER_A_EDICION", None, None
                            self.estado = "MENU_ACCION"
                            self.algoritmo_sel = 0
                            self._reproducir_nav()
                            return None, None, None
                        pygame.mixer.music.stop()
                        return "JUGAR", self.niveles[self.nivel_seleccionado], texto

            return None, None, None

        if evento.type != pygame.KEYDOWN:
            return None, None, None

        if self.estado == "MENU_PRINCIPAL":
            total = 3  # JUGAR, CONFIGURACION, SALIR
            if evento.key == pygame.K_UP:
                self.opcion_principal_sel = (self.opcion_principal_sel - 1) % total
                self._reproducir_nav()
            elif evento.key == pygame.K_DOWN:
                self.opcion_principal_sel = (self.opcion_principal_sel + 1) % total
                self._reproducir_nav()
            elif evento.key == pygame.K_RETURN:
                if self.opcion_principal_sel == 0:        # JUGAR
                    self.estado = "MENU_NIVELES"
                    self.nivel_seleccionado = 0
                elif self.opcion_principal_sel == 1:      # CONFIGURACION
                    self.estado = "CONFIGURACION"
                    self.opcion_config_sel = 0
                else:                                     # SALIR
                    import sys; pygame.quit(); sys.exit()
            elif evento.key == pygame.K_ESCAPE:
                import sys; pygame.quit(); sys.exit()

        elif self.estado == "CONFIGURACION":
            if evento.key == pygame.K_UP:
                self.opcion_config_sel = (self.opcion_config_sel - 1) % 3
                self._reproducir_nav()
            elif evento.key == pygame.K_DOWN:
                self.opcion_config_sel = (self.opcion_config_sel + 1) % 3
                self._reproducir_nav()
            elif evento.key == pygame.K_LEFT:
                if self.opcion_config_sel == 0:           # volumen musica
                    self.vol_musica = max(0, self.vol_musica - 1)
                    self._aplicar_vol_musica()
                elif self.opcion_config_sel == 1:         # volumen sonido
                    self.vol_sonido = max(0, self.vol_sonido - 1)
                    self._aplicar_vol_sonido()
            elif evento.key == pygame.K_RIGHT:
                if self.opcion_config_sel == 0:
                    self.vol_musica = min(10, self.vol_musica + 1)
                    self._aplicar_vol_musica()
                elif self.opcion_config_sel == 1:
                    self.vol_sonido = min(10, self.vol_sonido + 1)
                    self._aplicar_vol_sonido()
            elif evento.key == pygame.K_RETURN:
                if self.opcion_config_sel == 0:           # toggle musica ON/OFF
                    self.musica_activa = not self.musica_activa
                    if self.musica_activa:
                        pygame.mixer.music.set_volume(self.vol_musica / 10)
                        pygame.mixer.music.unpause()
                    else:
                        pygame.mixer.music.pause()
                elif self.opcion_config_sel == 1:         # toggle sonido ON/OFF
                    self.sonido_activo = not self.sonido_activo
                    self._aplicar_vol_sonido()
                else:                                     # VOLVER
                    self.estado = "MENU_PRINCIPAL"
                    self.opcion_principal_sel = 1
            elif evento.key == pygame.K_ESCAPE:
                self.estado = "MENU_PRINCIPAL"
                self.opcion_principal_sel = 0

        elif self.estado == "MENU_NIVELES":
            total = len(self.niveles) + 1
            if evento.key == pygame.K_UP:
                self.nivel_seleccionado = (self.nivel_seleccionado - 1) % max(total, 1)
                self._reproducir_nav()
            elif evento.key == pygame.K_DOWN:
                self.nivel_seleccionado = (self.nivel_seleccionado + 1) % max(total, 1)
                self._reproducir_nav()
            elif evento.key == pygame.K_RETURN:
                if self.nivel_seleccionado == len(self.niveles):
                    self.estado = "MENU_PRINCIPAL"
                    self.opcion_principal_sel = 0
                else:
                    self.estado = "MENU_ACCION"
                    self.nivel_accion_sel = 0
            elif evento.key == pygame.K_ESCAPE:
                self.estado = "MENU_PRINCIPAL"
                self.opcion_principal_sel = 0

        elif self.estado == "MENU_ACCION":
            opciones_accion = ["JUGAR", "EDITAR", "VOLVER"]
            if evento.key == pygame.K_UP:
                self.nivel_accion_sel = (self.nivel_accion_sel - 1) % 3
                self._reproducir_nav()
            elif evento.key == pygame.K_DOWN:
                self.nivel_accion_sel = (self.nivel_accion_sel + 1) % 3
                self._reproducir_nav()
            elif evento.key == pygame.K_RETURN:
                accion = opciones_accion[self.nivel_accion_sel]
                if accion == "VOLVER":
                    self.estado = "MENU_NIVELES"
                    self.nivel_accion_sel = 0
                elif accion == "JUGAR":
                    self.estado = "MENU_ALGORITMO"
                    self.algoritmo_sel = 0
                    self.origen_algoritmo = "MENU"
                elif accion == "EDITAR":
                    pygame.mixer.music.stop()
                    return "EDITAR", self.niveles[self.nivel_seleccionado], None
            elif evento.key == pygame.K_ESCAPE:
                self.estado = "MENU_NIVELES"
                self.nivel_accion_sel = 0

        elif self.estado == "MENU_ALGORITMO":
            opciones_algo = ["DFS", "Dijkstra", "A*", "VOLVER"]
            
            total_opciones = len(opciones_algo)
            if evento.key == pygame.K_UP:
                self.algoritmo_sel = (self.algoritmo_sel - 1) % total_opciones
                self._reproducir_nav()
            elif evento.key == pygame.K_DOWN:
                self.algoritmo_sel = (self.algoritmo_sel + 1) % total_opciones
                self._reproducir_nav()
            elif evento.key == pygame.K_RETURN:
                sel_text = opciones_algo[self.algoritmo_sel]
                if sel_text == "VOLVER":
                    if self.origen_algoritmo == "EDITOR":
                        self.origen_algoritmo = None
                        return "VOLVER_A_EDICION", None, None
                    else: # Si venimos de JUGAR directo (main menu)
                        self.estado = "MENU_ACCION"
                        self.algoritmo_sel = 0
                        self.origen_algoritmo = None
                        return None, None, None
                
                pygame.mixer.music.stop()
                self.origen_algoritmo = None
                return "JUGAR", self.niveles[self.nivel_seleccionado], sel_text
            elif evento.key == pygame.K_ESCAPE:
                if self.origen_algoritmo == "EDITOR":
                    self.origen_algoritmo = None
                    return "VOLVER_A_EDICION", None, None
                self.estado = "MENU_ACCION"
                self.algoritmo_sel = 0
                self.origen_algoritmo = None

        return None, None, None