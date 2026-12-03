import sdl2
import sdl2.ext
from PIL import Image
import numpy as np

import time
import pathlib
from dataclasses import dataclass
import pathlib
import sys
import os

ROOT_DIR = pathlib.Path(__file__).parent.resolve()

sys.path.append(str(ROOT_DIR))
import WaveFrontObjPasser

parent_dir = (ROOT_DIR / "../../").resolve()

sys.path.append(str(parent_dir))
import protoX

@dataclass
class Screen:
    width: int | None = None
    height: int | None = None

screen = Screen()

size_aspect_ratio = 200
focal = 150

screen.width  = size_aspect_ratio * 4
screen.height = size_aspect_ratio * 3

class Gapio:
    def __init__(self): ...
    def transformar_posicion_camara(self, v, p):
        return (
            v[0] + p[0],
            v[1] + p[1],
            v[2] + p[2]
        )
    def lado(self, inicio, fin, punto):
        return (
            (fin[0] - inicio[0]) * (punto[1] - inicio[1])
            - (fin[1] - inicio[1]) * (punto[0] - inicio[0])
        )

    def dentro_triangulo(self, p, a, b, c):
        r1 = self.lado(a, b, p)
        r2 = self.lado(b, c, p)
        r3 = self.lado(c, a, p)

        return (
            (r1 >= 0 and r2 >= 0 and r3 >= 0) or
            (r1 <= 0 and r2 <= 0 and r3 <= 0)
        )

    def proyectar(self, v, f):
        x, y, z = v
        if z <= 0:
            return None
        return (
            screen.width / 2 + f * x / z,
            screen.height / 2 - f * y / z
        )

    def cross(self, a, b):
        return a[0] * b[1] - a[1] * b[0]

    def uv_en_punto(self, p, a, b, c, uv_a, uv_b, uv_c):
        denom = self.cross((b[0] - a[0], b[1] - a[1]),
                      (c[0] - a[0], c[1] - a[1]))

        if denom == 0:
            return None  # triángulo degenerado

        w_b = self.cross((p[0] - a[0], p[1] - a[1]),
                    (c[0] - a[0], c[1] - a[1])) / denom

        w_c = self.cross((b[0] - a[0], b[1] - a[1]),
                    (p[0] - a[0], p[1] - a[1])) / denom

        w_a = 1.0 - w_b - w_c

        za, zb, zc = a[2], b[2], c[2]

        inv_z = w_a / za + w_b / zb + w_c / zc
        if inv_z == 0:
            return None

        u = (w_a * uv_a[0] / za +
             w_b * uv_b[0] / zb +
             w_c * uv_c[0] / zc) / inv_z

        v = (w_a * uv_a[1] / za +
             w_b * uv_b[1] / zb +
             w_c * uv_c[1] / zc) / inv_z

        z = 1.0 / inv_z
        
        return (u,v,z)

math_graphfics = Gapio()

# se inicializa en el bucle
# ZBF = [float("inf")] * ( ANCHO * ALTO )

# modelo
model = WaveFrontObjPasser.parse_obj(ROOT_DIR / "../../assets/modls/mario/mario.obj")

# Carga la imagen que se usará como textura
textura = Image.open( ROOT_DIR / "../../assets/modls/mario/mario.png" ).convert("RGB")
tex_pixels = np.asarray(textura)
tex_h, tex_w = tex_pixels.shape[:2]

sdl2.ext.init()

ventana = sdl2.SDL_CreateWindow(
    b"Triangulo con PySDL2",
    sdl2.SDL_WINDOWPOS_CENTERED,
    sdl2.SDL_WINDOWPOS_CENTERED,
    screen.width,
    screen.height,
    sdl2.SDL_WINDOW_SHOWN,
)

if not ventana:
    raise RuntimeError("No se pudo crear la ventana")

# Este ejemplo calcula los píxeles en la CPU; no usa un shader.
renderizador = sdl2.SDL_CreateRenderer(
    ventana,
    -1,
    sdl2.SDL_RENDERER_ACCELERATED
)

if not renderizador:
    raise RuntimeError("No se pudo crear el renderizador")

eventos = sdl2.SDL_Event()

@dataclass
class Engine:
    loop: bool
    update: bool
    fps: float

cam = [ 0, 0, 0 ]

apix = protoX.API()

engine=Engine(loop=True, update=True, fps=1/60)
def main_loop():
    while engine.loop:
        while sdl2.SDL_PollEvent(eventos):
            if eventos.type == sdl2.SDL_QUIT:
                engine.loop = False
                apix.exit()
            elif eventos.type == sdl2.SDL_KEYDOWN:
                tecla = eventos.key.keysym.sym

                if tecla == sdl2.SDLK_w:
                    cam[2] += 0.01
                    engine.update=True
                elif tecla == sdl2.SDLK_ESCAPE:
                    engine.loop = False
                    apix.exit()

        it=time.time()

        if engine.update:
            ZBF = [float("inf")] * ( screen.width * screen.height )
            # Fondo oscuro
            sdl2.SDL_SetRenderDrawColor(renderizador, 25, 25, 30, 255)
            sdl2.SDL_RenderClear(renderizador)
            for idm in range(len(model[3])):
                # UV asignadas a los vértices: (u, v)
                uv_a = model[1][ model[3][idm][0][1] ]
                uv_b = model[1][ model[3][idm][1][1] ]
                uv_c = model[1][ model[3][idm][2][1] ]

                a = model[0][ model[3][idm][0][0] ]
                b = model[0][ model[3][idm][1][0] ]
                c = model[0][ model[3][idm][2][0] ]
                a = math_graphfics.transformar_posicion_camara(a, cam)
                b = math_graphfics.transformar_posicion_camara(b, cam)
                c = math_graphfics.transformar_posicion_camara(c, cam)

                pa = math_graphfics.proyectar(a,focal)
                pb = math_graphfics.proyectar(b,focal)
                pc = math_graphfics.proyectar(c,focal)
                
                if pa is None or pb is None or pc is None:
                    continue
                
                ra = (*pa, a[2])
                rb = (*pb, b[2])
                rc = (*pc, c[2])
                
                # Calcula la caja mínima que contiene el triángulo y limítala a la ventana.
                min_x = max(0,         int(min(pa[0], pb[0], pc[0])))
                max_x = min(screen.width - 1, int(max(pa[0], pb[0], pc[0])))
                min_y = max(0,         int(min(pa[1], pb[1], pc[1])))
                max_y = min(screen.height - 1,  int(max(pa[1], pb[1], pc[1])))

                for y in range(min_y, max_y + 1):
                    for x in range(min_x, max_x + 1):
                        # Usar el centro del píxel suele dar un resultado más uniforme.
                        punto = (x + 0.5, y + 0.5)

                        if math_graphfics.dentro_triangulo(punto, ra, rb, rc):
                            # preguntas:
                            # el calculo de z deveria de estar dentro de la funcion uv_en_punto?
                            indice = x + y * screen.width
                            uvz = math_graphfics.uv_en_punto(punto, ra, rb, rc, uv_a, uv_b, uv_c) 
                            if uvz is not None:
                                u,v,z=uvz
                                if z < ZBF[indice]:
                                    ZBF[indice] = z
                                    #divujar
                                    # Pillow cuenta las filas desde arriba.
                                    tx = max(0, min(tex_w - 1, int(u * (tex_w - 1))))
                                    ty = max(0, min(tex_h - 1, int(v * (tex_h - 1))))

                                    r, g, b = tex_pixels[ty, tx]
                                    sdl2.SDL_SetRenderDrawColor(
                                        renderizador, int(r), int(g), int(b), 255
                                    )
                                    sdl2.SDL_RenderDrawPoint(renderizador, x, y)
            engine.update=False
            sdl2.SDL_RenderPresent(renderizador)

        if (time.time()-it)<engine.fps:
            time.sleep(engine.fps-(time.time()-it))

    sdl2.SDL_DestroyRenderer(renderizador)
    sdl2.SDL_DestroyWindow(ventana)
    sdl2.ext.quit()

main_loop()
