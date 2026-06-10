import os
import pygame
import pytmx

class Nivel:
    # Carga el mapa TMX y prepara muros, llaves, portal y sprites; lo usa main.py y editor_manager.py.
    def __init__(self, archivo_tmx, capa_muros="paredes", capa_objetos="objetos"):
        # pytmx necesita un modo de video para convertir imagenes con alpha
        if pygame.display.get_surface() is None:
            pygame.display.set_mode((1, 1))
        # Cargar datos de Tiled
        self.tmx_data = pytmx.load_pygame(archivo_tmx)
        self.ancho = self.tmx_data.width
        self.alto = self.tmx_data.height
        self.tile_size = self.tmx_data.tilewidth
        self.capa_muros_nombre = capa_muros
        self.capa_objetos_nombre = capa_objetos
        self.muros = self.extraer_muros()
        self.muros_borrados = set() # Nueva lista para muros eliminados
        self.llaves = self.extraer_posiciones_por_capa(self.capa_objetos_nombre)
        # Alias esperado por main.py
        self.llavesInitial = list(self.llaves)
        self.objetos_extra = [] # Nueva lista para llaves/portales añadidos en editor
        # El portal suele ser un punto unico, pero lo tratamos como lista por si acaso
        self.portal_pos = self.extraer_portal_pos()
        self.estado_edit = False # Para control del dibujado en editor

        # Diccionario para cachear sprites cargados del editor
        self.cache_sprites_editor = {}
        self.ruta_paleta_objetos = "sprites/paleta_objetos/"
        # La paleta toma automaticamente los PNG disponibles desde una sola carpeta y siempre agrega KEY y PORTAL
        self.nombres_sprites_disponibles = self.obtener_sprites_disponibles()
        self.sprite_llave = None
        self.sprite_portal = None
        self.cargar_paleta_sprites()

    # Recolecta los nombres de sprites disponibles para el editor; la usa __init__.
    def obtener_sprites_disponibles(self):
        nombres = []
        if os.path.isdir(self.ruta_paleta_objetos):
            for archivo in sorted(os.listdir(self.ruta_paleta_objetos)):
                if archivo.lower().endswith(".png"):
                    nombres.append(os.path.splitext(archivo)[0])

        nombres.extend(["KEY", "PORTAL"])
        return nombres

    # Carga la paleta visual del editor y los sprites especiales; la usa __init__.
    def cargar_paleta_sprites(self):
        if os.path.isdir(self.ruta_paleta_objetos):
            for archivo in sorted(os.listdir(self.ruta_paleta_objetos)):
                if not archivo.lower().endswith(".png"):
                    continue

                nombre = os.path.splitext(archivo)[0]
                if nombre in ["KEY", "PORTAL"]:
                    continue

                try:
                    img = pygame.image.load(os.path.join(self.ruta_paleta_objetos, archivo)).convert_alpha()
                    img = pygame.transform.scale(img, (self.tile_size, self.tile_size))
                    self.cache_sprites_editor[nombre] = img
                except Exception:
                    print(f"No se pudo cargar {nombre}")
        try:
            ruta_llave = "sprites/llaves/PNG/Transperent/Icon25.png"
            ruta_portal = "sprites/mapa_gris/PNG/Objects_separately/Grave_shadow1_9.png" 
            
            self.sprite_llave = pygame.image.load(ruta_llave).convert_alpha()
            # Reducir el tamaño de la llave (ej: 60% del tamaño del tile)
            tamaño_llave = int(self.tile_size * 0.6)
            self.sprite_llave = pygame.transform.scale(self.sprite_llave, (tamaño_llave, tamaño_llave))
            
            self.sprite_portal = pygame.image.load(ruta_portal).convert_alpha()
            self.sprite_portal = pygame.transform.scale(self.sprite_portal, (self.tile_size, self.tile_size))
            
            self.cache_sprites_editor["KEY"] = self.sprite_llave
            self.cache_sprites_editor["PORTAL"] = self.sprite_portal
        except Exception as e:
            print(f"Error cargando sprites especiales: {e}")

    # Extrae las celdas solidas del mapa; la usa __init__ para construir colisiones.
    def extraer_muros(self):
        muros = []
        try:
            capa = self.tmx_data.get_layer_by_name(self.capa_muros_nombre)
            if isinstance(capa, pytmx.TiledTileLayer):
                for x, y, gid in capa:
                    if gid != 0:
                        muros.append((x, y))
            else:
                print("Aviso: La capa 'paredes' no es de tiles")
        except ValueError:
            print(f"Advertencia: No se encontro la capa '{self.capa_muros_nombre}'")
        return muros

    # Lee posiciones de una capa de objetos o tiles; la usa __init__ para llaves y objetos.
    def extraer_posiciones_por_capa(self, nombre_capa):
        posiciones = []
        try:
            capa = self.tmx_data.get_layer_by_name(nombre_capa)
            if isinstance(capa, pytmx.TiledObjectGroup):
                for obj in capa:
                    if getattr(obj, "name", "") == "llave":
                        posiciones.append((int(obj.x // self.tile_size), int(obj.y // self.tile_size)))
            elif isinstance(capa, pytmx.TiledTileLayer):
                for x, y, gid in capa:
                    if gid != 0:
                        posiciones.append((x, y))
        except ValueError:
            pass
        return posiciones

    # Convierte coordenadas en pixeles a coordenadas de grilla; la usan main.py y editor_manager.py.
    def pixeles_a_grid(self, x_pixel, y_pixel):
        # Convierte (65, 512) a coordenadas de matriz (ej: 2, 16)
        return (int(x_pixel // self.tile_size), int(y_pixel // self.tile_size))

    # Busca la posicion del portal en el mapa; la usa __init__ y main.py.
    def extraer_portal_pos(self):
        try:
            capa = self.tmx_data.get_layer_by_name(self.capa_objetos_nombre)
            if isinstance(capa, pytmx.TiledObjectGroup):
                for obj in capa:
                    if getattr(obj, "name", "") == "portal":
                        return (int(obj.x // self.tile_size), int(obj.y // self.tile_size))
        except ValueError:
            pass
        return None

    # Marca un muro base para no dibujarlo ni colisionar; la usa editor_manager.py.
    def borrar_muro(self, gx, gy):
        """Marca un muro base para no ser dibujado ni colisionar."""
        if (gx, gy) in self.muros:
            self.muros_borrados.add((gx, gy))
            if (gx, gy) in self.muros:
                self.muros.remove((gx, gy))
            return True
        return False

    # Dibuja todas las capas de tiles visibles; la usa dibujar().
    def dibujar_capas(self, pantalla):
        """Dibuja todas las capas de tiles del mapa."""
        for layer in self.tmx_data.visible_layers:
            if isinstance(layer, pytmx.TiledTileLayer):
                # Aplicar opacidad de la capa si es necesario
                for x, y, gid in layer:
                    if layer.name == self.capa_muros_nombre and (x, y) in self.muros_borrados:
                        continue
                        
                    imagen = self.tmx_data.get_tile_image_by_gid(gid)
                    if imagen:
                        if layer.opacity < 1.0:
                            img_con_alpha = imagen.copy()
                            img_con_alpha.set_alpha(int(layer.opacity * 255))
                            pantalla.blit(img_con_alpha, (x * self.tile_size, y * self.tile_size))
                        else:
                            pantalla.blit(imagen, (x * self.tile_size, y * self.tile_size))

    # Dibuja el mapa, objetos, llaves y portal; la usan main.py y editor_manager.py.
    def dibujar(self, pantalla, llaves_restantes=None, portal_abierto=False, muros_extra=None):
        # Dibujar todas las capas de fondo y tiles
        self.dibujar_capas(pantalla)
        
        # Dibujar muros extra si existen (del editor)
        if muros_extra:
            for muro in muros_extra:
                gx, gy = muro['pos']
                nombre_img = muro['sprite']
                if nombre_img == "KEY" and self.sprite_llave:
                    # Centrar la llave en el tile
                    offset = (self.tile_size - self.sprite_llave.get_width()) // 2
                    pantalla.blit(self.sprite_llave, (gx * self.tile_size + offset, gy * self.tile_size + offset))
                elif nombre_img == "PORTAL" and self.sprite_portal:
                    pantalla.blit(self.sprite_portal, (gx * self.tile_size, gy * self.tile_size))
                elif nombre_img in self.cache_sprites_editor:
                    img_editor = self.cache_sprites_editor[nombre_img]
                    pantalla.blit(img_editor, (gx * self.tile_size, gy * self.tile_size))
                else:
                    pygame.draw.rect(pantalla, (200, 0, 0), (gx * self.tile_size, gy * self.tile_size, self.tile_size, self.tile_size))
            
        # Dibujar objetos de la capa de objetos (como llaves y portal)
        for layer in self.tmx_data.visible_layers:
            if isinstance(layer, pytmx.TiledObjectGroup) and layer.name == self.capa_objetos_nombre:
                for obj in layer:
                    grid_pos = (int(obj.x // self.tile_size), int(obj.y // self.tile_size))
                    # Dibujar llave solo si no ha sido recogida
                    if obj.name == "llave":
                        if llaves_restantes is not None and grid_pos in llaves_restantes:
                            # Preferir usar obj.gid si existe
                            gid = getattr(obj, "gid", None)
                            if gid:
                                imagen = self.tmx_data.get_tile_image_by_gid(gid)
                                if imagen:
                                    pantalla.blit(imagen, (obj.x, obj.y))
                            elif self.sprite_llave:
                                # Centrar la llave en el tile
                                offset = (self.tile_size - self.sprite_llave.get_width()) // 2
                                pantalla.blit(self.sprite_llave, (grid_pos[0] * self.tile_size + offset, grid_pos[1] * self.tile_size + offset))
                            else:
                                # Si no tiene GID (es un objeto forma), dibujar un placeholder
                                pygame.draw.rect(pantalla, (255, 255, 0), (obj.x, obj.y, obj.width, obj.height))
                    # Dibujar portal solo si esta abierto
                    elif obj.name == "portal":
                        gid = getattr(obj, "gid", None)
                        if portal_abierto or self.estado_edit: 
                            if gid:
                                imagen = self.tmx_data.get_tile_image_by_gid(gid)
                                if imagen:
                                    pantalla.blit(imagen, (obj.x, obj.y))
                                else:
                                    # Fallback al sprite manual si el GID falla
                                    if self.sprite_portal:
                                        pantalla.blit(self.sprite_portal, (obj.x, obj.y))
                                    else:
                                        pygame.draw.rect(pantalla, (0, 0, 255), (obj.x, obj.y, obj.width, obj.height))
                            elif self.sprite_portal:
                                pantalla.blit(self.sprite_portal, (obj.x, obj.y))
                            else:
                                pygame.draw.rect(pantalla, (0, 0, 255), (obj.x, obj.y, obj.width, obj.height))
                        
                        if self.estado_edit:
                             pygame.draw.rect(pantalla, (0, 255, 255), (obj.x, obj.y, obj.width, obj.height), 2)
