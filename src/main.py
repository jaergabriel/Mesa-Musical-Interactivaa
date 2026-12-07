import cv2
import json
import os
import sys
import pygame
from deteccion_laser import detectar_laser
from sonidos import cargar_sonido, reproducir

mouse_x, mouse_y = 0, 0

def eventos_mouse(event, x, y, flags, param):
    global mouse_x, mouse_y
    if event == cv2.EVENT_MOUSEMOVE:
        mouse_x, mouse_y = x, y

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

cap = cv2.VideoCapture(1) 
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640) 
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.25)
cap.set(cv2.CAP_PROP_EXPOSURE, -6) 

cv2.namedWindow("Mesa Musical")
cv2.setMouseCallback("Mesa Musical", eventos_mouse)

# --- EL SALVADOR DEL AUDIO: EL RELOJ (CLOCK) ---
clock = pygame.time.Clock()

while True:
    # Limitamos a 30 FPS. Esto evita que el audio se sature.
    clock.tick(30) 

    ret, frame = cap.read()
    if not ret: break

    pos = (mouse_x, mouse_y)
    zona_actual = -1 
    
    if pos:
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

            if zona_actual < 10: 
                if banco_actual == "A": canal_fijo.set_volume(1.0) 
                else: canal_fijo.set_volume(0.8) 
                canal_fijo.play(sonidos_actuales[zona_actual])
                canal_actual = canal_fijo
            elif zona_actual == 10: 
                banco_actual = "A"; sonidos_actuales = sonidos_bancoA
                canal_fijo.play(sonidos_controles[0]); canal_actual = canal_fijo
            elif zona_actual == 11: 
                banco_actual = "B"; sonidos_actuales = sonidos_bancoB
                canal_fijo.play(sonidos_controles[0]); canal_actual = canal_fijo
            elif zona_actual == 12: 
                canal_fijo.play(sonidos_controles[0]); canal_actual = canal_fijo
            elif zona_actual == 13: 
                canal_fijo.play(sonidos_controles[3]); canal_actual = canal_fijo
            elif zona_actual == 14: 
                canal_fijo.play(sonidos_controles[1]); canal_actual = canal_fijo
            elif zona_actual == 15: 
                canal_fijo.play(sonidos_controles[2]); canal_actual = canal_fijo
            elif zona_actual == 16: 
                canal_plato.set_volume(0.5) 
                canal_plato.play(sonidos_plato[3], loops=-1) 
                canal_fx.set_volume(0.3) 
                canal_fx.play(sonidos_plato[1]) 
                plato_activo = True
                print("Vinilo ON + Riser")

        # --- LÓGICA DEL SCRATCH SIN BLOQUEOS ---
        if zona_actual == 16:
            velocidad = abs(cx - x_anterior)
            
            # Si la velocidad es buena y el canal está libre (no está sonando ya)
            if velocidad > 15 and not canal_scratch.get_busy(): 
                canal_scratch.play(sonidos_plato[0]) 
                print("🔥 ¡SCRATCH!")
                
        elif zona_actual == -1 and zona_anterior == 16 and plato_activo:
            canal_plato.stop()
            canal_fx.set_volume(0.15) 
            canal_fx.play(sonidos_plato[2]) 
            plato_activo = False
            print("Vinilo OFF + Drop")

        if pos: x_anterior = cx
        zona_anterior = zona_actual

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
        cv2.rectangle(frame, (x, y), (x + w, y + h), color, grosor)
        cv2.putText(frame, str(i), (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

    cv2.imshow("Mesa Musical", frame)
    cv2.waitKey(1) 
    if cv2.getWindowProperty("Mesa Musical", cv2.WND_PROP_VISIBLE) < 1:
        break

cap.release()
cv2.destroyAllWindows()