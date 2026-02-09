import random
from rich import print
from rich.panel import Panel

POSICIONES = ("GK", "DEF", "ATQ")

class Jugador:
    def __init__(self, nombre, es_usuario=False, posicion="ATQ", edad=None, habilidad=None, contrato=None):
        self.nombre = nombre
        self.es_usuario = es_usuario
        self.posicion = posicion
        self.edad = edad if edad is not None else (17 if es_usuario else random.randint(18, 34)) # Edad aleatoria para IA
        # Usuario arranca como delantero debutante decente
        self.habilidad = habilidad if habilidad is not None else (random.randint(15, 45) if not es_usuario else random.randint(35, 50))
        self.energia = 100
        self.goles_totales = 0
        self.dias_lesion = 0
        self.dias_consecutivos_lesionado = 0
        self.estado = "activo"
        self.valor_mercado = self.calcular_valor_mercado()
        self.contrato = contrato if contrato is not None else random.randint(1, 3) # Años de contrato inicial
        self.equipo_actual = None
        
        # Historial de carrera
        self.goles_carrera = 0
        self.titulos_liga = 0
        self.titulos_goleador = 0
        self.temporadas_jugadas = 0
        self.historial_equipos = [] # Lista de dicts {'equipo': str, 'inicio': int, 'fin': str/int}
        self.record_goles_temporada = 0
        self.record_goles_anio = 2026

    def mostrar_stats(self, nombre_equipo="Agente Libre", anio_actual=2026):
        estado_salud = f"[bold red]LESIONADO ({self.dias_lesion} días)[/bold red]" if self.dias_lesion > 0 else "[green]Saludable[/green]"
        contrato_str = f"{self.contrato} años" if self.contrato > 0 else "[bold yellow]LIBRE[/bold yellow]"
        contenido = f"""
Equipo: [bold magenta]{nombre_equipo}[/bold magenta]
Edad: {self.edad} | Año: {anio_actual}
Posición: {self.posicion}
Habilidad: [bold cyan]{self.habilidad}[/bold cyan] | Energía: [bold yellow]{self.energia}%[/bold yellow]
Estado: {estado_salud}
Contrato: {contrato_str}
Goles Actuales: {self.goles_totales}
"""
        print(Panel(contenido, title=f"[bold]{self.nombre.upper()}[/bold]", expand=False))

    def mostrar_estadisticas_carrera(self):
        historial_str = ""
        if not self.historial_equipos:
            historial_str = "Debutante"
        else:
            for h in self.historial_equipos:
                fin = h['fin'] if h['fin'] != "Actual" else "Presente"
                historial_str += f"{h['equipo']} ({h['inicio']} - {fin})\n"

        contenido = f"""
Goles Carrera: {self.goles_carrera}
Títulos de Liga: {self.titulos_liga}
Botines de Oro: {self.titulos_goleador}
Valor de Mercado: [bold green]${self.valor_mercado:,}[/bold green]
Récord Goles en una Temp: {self.record_goles_temporada} ({self.record_goles_anio})

[bold]Historial de Clubes:[/bold]
{historial_str}
"""
        print(Panel(contenido, title="[bold gold1]ESTADÍSTICAS DE CARRERA[/bold gold1]", expand=False))

    def actualizar_historial(self, nombre_equipo, anio):
        # Si es el primer equipo
        if not self.historial_equipos:
            self.historial_equipos.append({'equipo': nombre_equipo, 'inicio': anio, 'fin': "Actual"})
            return

        # Si cambiamos de equipo
        ultimo = self.historial_equipos[-1]
        if ultimo['equipo'] != nombre_equipo:
            ultimo['fin'] = anio
            self.historial_equipos.append({'equipo': nombre_equipo, 'inicio': anio, 'fin': "Actual"})

    def check_lesion(self):
        # Probabilidad reducida drásticamente.
        # Factor de riesgo base bajo, aumenta si la energía es crítica (<30)
        prob_lesion = (100 - self.energia) / 2000 
        if random.random() < prob_lesion:
            # Lesiones suelen ser de 1 a 6 días. Muy raro que sean graves.
            self.dias_lesion = random.randint(1, 6)
            if random.random() < 0.05: # 5% de chance de lesión grave
                self.dias_lesion = random.randint(14, 30)
            return True
        return False

    def aplicar_consecuencias_lesion(self):
        """
        Probabilidad diaria de perder 1 punto de habilidad mientras dure la lesión.
        Escala 10% por día consecutivo lesionado (1 día = 10%, 2 días = 20%, ...).
        Se resetea al recuperarse.
        """
        chance = min(1.0, 0.10 * self.dias_consecutivos_lesionado)
        if random.random() < chance:
            self.habilidad = max(1, self.habilidad - 1)
            return True
        return False

    def actualizar_valor_partido(self, goles):
        if goles > 0:
            # Subida mínima por gol (ej 1% por gol)
            aumento = int(self.valor_mercado * (0.01 * goles))
            self.valor_mercado += aumento
        else:
            # Baja mínima por no marcar (0.5%)
            disminucion = int(self.valor_mercado * 0.005)
            self.valor_mercado = max(10000, self.valor_mercado - disminucion)

    def finalizar_temporada(self, gano_liga=False, gano_botin=False, anio_actual=2026):
        self.goles_carrera += self.goles_totales
        
        # Chequeo de récord
        if self.goles_totales > self.record_goles_temporada:
            self.record_goles_temporada = self.goles_totales
            self.record_goles_anio = anio_actual
        
        # Actualización de Valor de Mercado (igual para IA y usuario)
        if gano_liga: 
            self.valor_mercado += 100000 + int(self.valor_mercado * 0.10)
        else:
            self.valor_mercado -= int(self.valor_mercado * 0.05)
        
        if gano_botin: 
            self.valor_mercado += 200000 + int(self.valor_mercado * 0.15)
        
        if self.goles_totales < 10:
            self.valor_mercado -= int(self.valor_mercado * 0.10)
        
        self.valor_mercado = max(10000, int(self.valor_mercado))

        self.goles_totales = 0 # Reiniciamos para la nueva temporada
        if self.contrato > 0: self.contrato -= 1
        self.edad += 1
        self.temporadas_jugadas += 1

    # --- Utilidades de generación / valoración ---
    def calcular_valor_mercado(self):
        # Valor simple dependiente de habilidad y edad
        factor_edad = max(0.5, 1 - abs(28 - self.edad) * 0.03)
        base = self.habilidad ** 2 * 120
        jitter = random.uniform(0.95, 1.05)
        return max(10000, int(base * factor_edad * jitter))
