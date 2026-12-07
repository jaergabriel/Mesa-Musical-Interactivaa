import cv2
import json
import os
import sys
import pygame
import threading
import time
from deteccion_laser import detectar_laser
from sonidos import cargar_sonido, reproducir

mouse_x, mouse_y = 0, 0
click_realizado = False # NUEVO: Para detectar el clic del botón

def eventos_mouse(event, x, y, flags, param):
    global mouse_x, mouse_y, click_realizado
    if event == cv2.EVENT_MOUSEMOVE:
        mouse_x, mouse_y = x, y
    elif event == cv2.EVENT_LBUTTONDOWN:
        click_realizado = True # Detecta el clic

if not os.path.exists("zonas.json"):
    os.system("python src/calibracion.py")

with open("zonas.json", "r") as f:
    zonas = json.load(f)
with open("config.json", "r") as f:
    config = json.load(f)

sonidos_bancoA = [cargar_sonido(ruta) for ruta in config["bancoA"]]
sonidos_bancoB = [cargar_sonido(ruta) for ruta in config["bancoB"]]
sonidos_controles = [cargar_sonido(ruta) for ruta in config["controles"]]
sonidos_plato = [cargar_sonido(ruta) for ruta in config["plato"]]

banco_actual = "A" 
sonidos_actuales = sonidos_bancoA
zona_anterior = -1
canal_actual = None 

plato_activo = False
x_anterior = 0
canal_plato = pygame.mixer.Channel(20) 
canal_fx = pygame.mixer.Channel(22)    
canal_scratch = pygame.mixer.Channel(21) 

grabando = False
reproduciendo = False
pista_grabada = []
tiempo_inicio_grabacion = 0

def hilo_reproduccion():
    global reproduciendo
    reproduciendo = True
    tiempo_inicio_play = time.time()
    
    for tiempo_nota, zona_nota, sonido_nota in pista_grabada:
        if not reproduciendo:
            break 
        
        while (time.time() - tiempo_inicio_play) < tiempo_nota:
            if not reproduciendo: break
            time.sleep(0.01) 
            
        if reproduciendo:
            sonido_nota.play()
            
    reproduciendo = False

cap = cv2.VideoCapture(0) 
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640) 
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.25)
cap.set(cv2.CAP_PROP_EXPOSURE, -6) 

cv2.namedWindow("Mesa Musical")
cv2.setMouseCallback("Mesa Musical", eventos_mouse)
clock = pygame.time.Clock()

# --- PANTALLA DE INICIO PERFECTAMENTE CENTRADA ---
ret, frame_inicio = cap.read()
pantalla_inicio = True

while pantalla_inicio:
    overlay = frame_inicio.copy()
    cv2.rectangle(overlay, (0, 0), (640, 480), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.7, frame_inicio, 0.3, 0, frame_inicio)
    
    # Calculamos el tamaño de los textos para centrarlos
    text1 = "MESA MUSICAL INTERACTIVA"
    (w1, h1), _ = cv2.getTextSize(text1, cv2.FONT_HERSHEY_SIMPLEX, 1, 3)
    cv2.putText(frame_inicio, text1, ((640 - w1) // 2, 200), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 3)
    
    text2 = "Presiona ESPACIO para comenzar"
    (w2, h2), _ = cv2.getTextSize(text2, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)
    cv2.putText(frame_inicio, text2, ((640 - w2) // 2, 260), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
    
    text3 = "By Jaer & Tigers"
    (w3, h3), _ = cv2.getTextSize(text3, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)
    cv2.putText(frame_inicio, text3, ((640 - w3) // 2, 320), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 255), 2)
    
    cv2.imshow("Mesa Musical", frame_inicio)
    
    if cv2.waitKey(1) & 0xFF == 32:
        pantalla_inicio = False

print("Mesa Musical iniciada.")

while True:
    clock.tick(30) 
    ret, frame = cap.read()
    if not ret: break

    # --- BOTÓN DE RECALIBRAR (Esquina superior izquierda) ---
    cv2.rectangle(frame, (10, 10), (160, 40), (0, 255, 255), -1) # Fondo amarillo
    cv2.putText(frame, "RECALIBRAR", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
    
    # Lógica de clic en el botón
    if click_realizado:
        if 10 < mouse_x < 160 and 10 < mouse_y < 40:
            print("Abriendo calibración...")
            cap.release()
            cv2.destroyAllWindows()
            os.system("python src/calibracion.py") # Ejecuta la calibración
            with open("zonas.json", "r") as f: # Recarga las zonas nuevas
                zonas = json.load(f)
            cv2.namedWindow("Mesa Musical")
            cv2.setMouseCallback("Mesa Musical", eventos_mouse)
        click_realizado = False

    pos = (mouse_x, mouse_y)
    zona_actual = -1 
    
    # Ignorar la zona si el mouse está sobre el botón de recalibrar
    if pos and not (10 < mouse_x < 160 and 10 < mouse_y < 40):
        cx, cy = pos
        cv2.circle(frame, (cx, cy), 10, (0, 255, 0), -1) 
        
        margen = 0 
        for i, (x, y, w, h) in enumerate(zonas):
            if (x - margen) < cx < (x + w + margen) and (y - margen) < cy < (y + h + margen):
                zona_actual = i
                break

        if zona_actual != -1 and zona_actual != zona_anterior:
            
            if canal_actual is not None and zona_anterior < 5 and banco_actual == "B":
                canal_actual.fadeout(400)

            canal_fijo = pygame.mixer.Channel(zona_actual)
            
            if zona_anterior >= 0 and zona_anterior < 5: 
                canal_fijo.fadeout(200) 
            else:
                canal_fijo.stop()

            # --- INSTRUMENTOS ---
            if zona_actual < 10: 
                if banco_actual == "A": canal_fijo.set_volume(1.0) 
                else: canal_fijo.set_volume(0.8) 
                canal_fijo.play(sonidos_actuales[zona_actual])
                canal_actual = canal_fijo
                
                if grabando:
                    tiempo_actual = time.time() - tiempo_inicio_grabacion
                    pista_grabada.append((tiempo_actual, zona_actual, sonidos_actuales[zona_actual]))
                    print(f"Grabado: Nota {zona_actual} en segundo {tiempo_actual:.2f}")

            # --- CONTROLES ---
            elif zona_actual == 10: 
                banco_actual = "A"; sonidos_actuales = sonidos_bancoA
                print("🔀 CAMBIADO A BANCO A")
                canal_fijo.play(sonidos_controles[0]); canal_actual = canal_fijo
            elif zona_actual == 11: 
                banco_actual = "B"; sonidos_actuales = sonidos_bancoB
                print("🔀 CAMBIADO A BANCO B")
                canal_fijo.play(sonidos_controles[0]); canal_actual = canal_fijo
            
            elif zona_actual == 12: # REC
                grabando = True
                tiempo_inicio_grabacion = time.time()
                print("🔴 GRABANDO...")
                canal_fijo.play(sonidos_controles[0]); canal_actual = canal_fijo
                
            elif zona_actual == 13: # PLAY
                if len(pista_grabada) > 0 and not reproduciendo:
                    print("▶️ REPRODUCIENDO PISTA...")
                    hilo = threading.Thread(target=hilo_reproduccion)
                    hilo.daemon = True
                    hilo.start()
                elif len(pista_grabada) == 0:
                    print("La pista está vacía.")
                canal_fijo.play(sonidos_controles[3]); canal_actual = canal_fijo
                
            elif zona_actual == 14: # STOP
                grabando = False
                reproduciendo = False
                print("⏹️ DETENIDO.")
                canal_fijo.play(sonidos_controles[1]); canal_actual = canal_fijo
                
            elif zona_actual == 15: # DEL
                grabando = False
                reproduciendo = False
                pista_grabada = [] 
                print("🗑️ PISTA BORRADA.")
                canal_fijo.play(sonidos_controles[2]); canal_actual = canal_fijo
                
            # --- PLATO ---
            elif zona_actual == 16: 
                canal_plato.set_volume(0.5) 
                canal_plato.play(sonidos_plato[3], loops=-1) 
                canal_fx.set_volume(0.3) 
                canal_fx.play(sonidos_plato[1]) 
                plato_activo = True
                
                if grabando:
                    tiempo_actual = time.time() - tiempo_inicio_grabacion
                    pista_grabada.append((tiempo_actual, zona_actual, sonidos_plato[3]))
                    print(f"Grabado: Plato DJ en segundo {tiempo_actual:.2f}")

        if zona_actual == 16:
            velocidad = abs(cx - x_anterior)
            if velocidad > 15 and not canal_scratch.get_busy(): 
                canal_scratch.play(sonidos_plato[0]) 
                if grabando:
                    tiempo_actual = time.time() - tiempo_inicio_grabacion
                    pista_grabada.append((tiempo_actual, 16, sonidos_plato[0]))
                    print(f"Grabado: Scratch en segundo {tiempo_actual:.2f}")
                    
        elif zona_actual == -1 and zona_anterior == 16 and plato_activo:
            canal_plato.stop()
            canal_fx.set_volume(0.15) 
            canal_fx.play(sonidos_plato[2]) 
            plato_activo = False

        if pos: x_anterior = cx
        zona_anterior = zona_actual

    # --- DIBUJO DE LAS ZONAS ---
    for i, (x, y, w, h) in enumerate(zonas):
        if i < 5: color = (255, 255, 0)    
        elif i < 10: color = (255, 0, 255)  
        elif i < 12: color = (0, 255, 0)    
        elif i < 16: color = (0, 255, 255)  
        else: color = (255, 0, 0)           

        grosor = 2 
        if i == zona_actual:
            color = (255, 255, 255) 
            grosor = 4              
            
        if grabando and i == 12:
            color = (0, 0, 255) 

        cv2.rectangle(frame, (x, y), (x + w, y + h), color, grosor)
        cv2.putText(frame, str(i), (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

    # --- INDICADORES DE ESTADO ---
    if grabando:
        cv2.putText(frame, "GRABANDO", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3) # Lo bajé un poco para que no choque con el botón
    elif reproduciendo:
        cv2.putText(frame, "REPRODUCIENDO", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3)

    cv2.imshow("Mesa Musical", frame)
    cv2.waitKey(1) 
    if cv2.getWindowProperty("Mesa Musical", cv2.WND_PROP_VISIBLE) < 1:
        break

cap.release()
cv2.destroyAllWindows()