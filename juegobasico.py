import pygame
import random
import sys

# ---------------- CONFIGURACIÓN ----------------
pygame.init()
ANCHO, ALTO = 900, 600
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("⚠️ Alerta CO – Juego Educativo")
clock = pygame.time.Clock()

# Colores
BLANCO = (255, 255, 255)
NEGRO = (0, 0, 0)
GRIS = (200, 200, 200)
AZUL = (70, 130, 230)
VERDE = (60, 200, 60)
ROJO = (220, 50, 50)
AMARILLO = (240, 200, 60)
NARANJA = (250, 130, 40)

# Fuentes
font = pygame.font.SysFont("arial", 24)
font_big = pygame.font.SysFont("arial", 38, bold=True)
font_small = pygame.font.SysFont("arial", 18)

# Jugador
jugador = pygame.Rect(100, 480, 50, 60)
velocidad = 5

# Objetos del entorno
ventana = pygame.Rect(100, 100, 80, 60)
estufa = pygame.Rect(600, 480, 80, 60)
detector = pygame.Rect(400, 420, 25, 25)

ventana_abierta = False
estufa_encendida = True
detector_colocado = False
alarma_sonando = False

# Variables ambientales
co_nivel = 10.0  # ppm inicial seguro
tiempo = 0
tiempo_objetivo = 120  # segundos por nivel
nivel_actual = 1
mensaje = ""
mensaje_timer = 0

# Consejos educativos
tips = [
    "Abrí ventanas y puertas para ventilar el ambiente.",
    "No dejes calefactores encendidos toda la noche.",
    "Usá detectores de CO con alarma sonora.",
    "Si el detector suena: evacuá y ventilá el lugar.",
    "Revisá estufas y calefones con gasistas matriculados.",
]

# ---------------- FUNCIONES ----------------
def mostrar_texto(texto, x, y, color=NEGRO, fuente=font):
    img = fuente.render(texto, True, color)
    pantalla.blit(img, (x, y))

def mensaje_central(texto, color=NEGRO):
    render = font_big.render(texto, True, color)
    rect = render.get_rect(center=(ANCHO//2, 80))
    pantalla.blit(render, rect)

def mostrar_mensaje_temporal(texto, tiempo_mostrar=3):
    global mensaje, mensaje_timer
    mensaje = texto
    mensaje_timer = tiempo_mostrar

def actualizar_co(dt):
    global co_nivel, alarma_sonando
    # CO base aumenta lentamente
    co_nivel += 0.05 * dt

    # Si la estufa está encendida, genera CO
    if estufa_encendida:
        co_nivel += 0.5 * dt
        # Si el jugador está cerca de la estufa, más exposición
        dist = abs(jugador.centerx - estufa.centerx)
        if dist < 150:
            co_nivel += (150 - dist) / 150 * 0.5 * dt

    # Ventana abierta reduce CO
    if ventana_abierta:
        co_nivel -= 1.5 * dt
    # Detector colocado reduce un poco
    if detector_colocado:
        co_nivel -= 0.3 * dt

    # No puede ser negativo
    co_nivel = max(0, co_nivel)

    # Alarma si CO alto
    alarma_sonando = co_nivel > 150

def draw_entorno():
    pantalla.fill((240, 240, 250))
    pygame.draw.rect(pantalla, (220, 220, 210), (0, 540, ANCHO, 60))  # piso

    # Ventana
    color_ventana = AZUL if ventana_abierta else GRIS
    pygame.draw.rect(pantalla, color_ventana, ventana)
    mostrar_texto("Ventana (O): " + ("Abierta" if ventana_abierta else "Cerrada"), ventana.x - 20, ventana.y - 30)

    # Estufa
    color_estufa = ROJO if estufa_encendida else GRIS
    pygame.draw.rect(pantalla, color_estufa, estufa)
    mostrar_texto("Estufa (E): " + ("Encendida" if estufa_encendida else "Apagada"), estufa.x - 20, estufa.y - 30)

    # Detector
    color_det = AMARILLO if detector_colocado else GRIS
    pygame.draw.rect(pantalla, color_det, detector)
    mostrar_texto("Detector (D): " + ("Colocado" if detector_colocado else "No colocado"), detector.x - 50, detector.y - 30)

    # Jugador
    pygame.draw.rect(pantalla, AZUL, jugador)

def barra_co():
    ancho_barra = 400
    alto_barra = 25
    x, y = 50, 30
    pygame.draw.rect(pantalla, NEGRO, (x - 2, y - 2, ancho_barra + 4, alto_barra + 4))
    porcentaje = min(co_nivel / 200, 1)
    if co_nivel < 60:
        color = VERDE
    elif co_nivel < 120:
        color = AMARILLO
    elif co_nivel < 180:
        color = NARANJA
    else:
        color = ROJO
    pygame.draw.rect(pantalla, color, (x, y, ancho_barra * porcentaje, alto_barra))
    mostrar_texto(f"CO: {int(co_nivel)} ppm", x + ancho_barra + 20, y - 2)

def mostrar_hud():
    mostrar_texto(f"Tiempo: {int(tiempo)}s / {tiempo_objetivo}s", 600, 30)
    mostrar_texto(f"Nivel {nivel_actual}", 780, 30)
    consejo = tips[int(tiempo) // 6 % len(tips)]
    mostrar_texto("💡 " + consejo, 50, 560, (0, 0, 80), font_small)

# ---------------- BUCLE PRINCIPAL ----------------
corriendo = True
ganaste = False

while corriendo:
    dt = clock.tick(60) / 1000.0  # segundos
    tiempo += dt

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            corriendo = False
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                corriendo = False
            if evento.key == pygame.K_o:
                ventana_abierta = not ventana_abierta
                mostrar_mensaje_temporal("Ventana " + ("abierta" if ventana_abierta else "cerrada"))
            if evento.key == pygame.K_e:
                estufa_encendida = not estufa_encendida
                mostrar_mensaje_temporal("Estufa " + ("encendida" if estufa_encendida else "apagada"))
            if evento.key == pygame.K_d:
                detector_colocado = not detector_colocado
                mostrar_mensaje_temporal("Detector " + ("colocado" if detector_colocado else "retirado"))

    # Movimiento del jugador
    teclas = pygame.key.get_pressed()
    if teclas[pygame.K_LEFT]:
        jugador.x -= velocidad
    if teclas[pygame.K_RIGHT]:
        jugador.x += velocidad
    jugador.x = max(0, min(ANCHO - jugador.width, jugador.x))

    # Actualizar niveles de CO
    actualizar_co(dt)

    # Comprobar condiciones de derrota o victoria
    if co_nivel >= 200:
        corriendo = False
        ganaste = False
        mensaje = "¡PELIGRO! Te intoxicás con CO. Fin del juego."
    elif tiempo >= tiempo_objetivo:
        corriendo = False
        ganaste = True
        mensaje = "¡Excelente! Mantuviste el CO en niveles seguros."

    # Dibujar todo
    draw_entorno()
    barra_co()
    mostrar_hud()

    # Mensaje temporal
    if mensaje_timer > 0:
        mostrar_texto(mensaje, 300, 80, NARANJA, font_big)
        mensaje_timer -= dt

    # Alarma
    if alarma_sonando:
        pygame.draw.circle(pantalla, ROJO, (450, 150), 30)
        mostrar_texto("Detector ACTIVADO 🚨", 400, 190, ROJO, font_big)

    pygame.display.flip()

# ---------------- PANTALLA FINAL ----------------
pantalla.fill(BLANCO)
color = VERDE if ganaste else ROJO
mensaje_central(mensaje, color)
mostrar_texto("Lecciones:", 150, 250, NEGRO, font_big)
mostrar_texto("- Ventilar reduce el CO en el ambiente.", 170, 300)
mostrar_texto("- Las fuentes de gas deben revisarse cada año.", 170, 330)
mostrar_texto("- El detector de CO puede salvar vidas.", 170, 360)
mostrar_texto("Presioná ESC para salir.", 170, 420, NEGRO, font)
pygame.display.flip()

# Esperar cierre
esperando = True
while esperando:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            esperando = False
        if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
            esperando = False
pygame.quit()
sys.exit()
