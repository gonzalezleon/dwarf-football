import random
from rich import print

def simular_partido(jugador, nivel_rival=40):
    penalizacion_lesion = 0
    
    # Si está lesionado (>1 día), no debería jugar (regla estricta)
    # El manager debería bloquear esto, pero por seguridad retornamos 0
    if jugador.dias_lesion > 1:
        return 0
    elif jugador.dias_lesion == 1:
        # Juega con molestia (último día): penalización y riesgo
        penalizacion_lesion = 20

    # 1. Consecuencias de la fatiga: Si jugás cansado, tu habilidad efectiva baja
    penalizacion_fatiga = max(0, (50 - jugador.energia) / 2)
    habilidad_efectiva = jugador.habilidad - penalizacion_fatiga - penalizacion_lesion
    
    # 2. Lógica de goles (Distribución de Poisson simplificada)
    # Comparamos tu habilidad contra el nivel del rival
    performance = habilidad_efectiva + random.randint(-20, 20)
    diferencia = performance - nivel_rival
    
    # Calculamos cuántas chances de gol tenés hoy (máximo 6)
    chances = random.randint(1, 6)
    goles_en_partido = 0
    
    for _ in range(chances):
        # Cada chance requiere un "dado" alto para ser gol
        # Si la diferencia es positiva, es más fácil.
        # Ajuste: Aumentamos el umbral base a 85 para que no sea tan fácil meter goles siempre
        # y reducimos el impacto de la diferencia dividiéndola por 2.
        if random.randint(1, 100) + (diferencia / 2) > 85:
            goles_en_partido += 1
    
    # 3. Impacto físico
    jugador.goles_totales += goles_en_partido
    # Si es usuario gasta energía, si es IA (es_usuario=False) no importa tanto, pero lo hacemos igual
    desgaste = random.randint(15, 30)
    jugador.energia = max(0, jugador.energia - desgaste)
    
    # Check de lesión por jugar. Si juega con molestia (1 día), riesgo muy alto de recaída.
    riesgo_extra = 0.3 if jugador.dias_lesion == 1 else 0
    
    if random.random() < riesgo_extra or jugador.check_lesion():
        if jugador.es_usuario: 
            print("[bold red]¡CRACK! Sentiste un pinchazo. Te lesionaste durante el partido.[/bold red]")
            if riesgo_extra > 0: jugador.dias_lesion += random.randint(5, 15) # Recaída
    
    return goles_en_partido