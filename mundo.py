# mundo.py
import random
from jugador import Jugador
from rich import print
from rich.table import Table
from config import TOTAL_FECHAS_DEFAULT, NIVEL_RIVAL_BASE

class Equipo:
    def __init__(self, nombre):
        self.nombre = nombre
        self.plantilla = []
        self.puntos = 0
        self.goles_a_favor = 0
        # Simulamos historia previa (0 a 30 títulos)
        self.titulos = random.randint(0, 30)
        # Fondo de inversión (Presupuesto)
        self.presupuesto = random.randint(500_000, 5_000_000)

    def agregar_jugador(self, jugador):
        self.plantilla.append(jugador)
    
    def reset_stats(self):
        self.puntos = 0

class Liga:
    def __init__(self, nombre_liga):
        self.nombre = nombre_liga
        self.equipos = []
        self.fecha_actual = 1
        self.total_fechas = TOTAL_FECHAS_DEFAULT  # 6 equipos -> 5 rivales x 2 (ida y vuelta) = 10 fechas
        self.crear_estructura()

    def crear_estructura(self):
        nombres_clubes = ["Boca", "River", "Independiente", "Racing", "San Lorenzo", "Talleres"]
        nombres_pila = ["Juan", "Carlos", "Luis", "Pedro", "Miguel", "Jorge", "Santiago", "Mateo", "Nicolas", "Diego", "Enzo", "Julian"]
        apellidos = ["Perez", "Gonzalez", "Rodriguez", "Lopez", "Martinez", "Garcia", "Fernandez", "Torres", "Ramirez", "Diaz", "Romero", "Sosa"]
        
        for n in nombres_clubes:
            eq = Equipo(n)
            # Creamos un rival por equipo con nombre real
            rival = Jugador(f"{random.choice(nombres_pila)} {random.choice(apellidos)}", es_usuario=False)
            eq.agregar_jugador(rival)
            self.equipos.append(eq)

    def simular_fecha(self, jugador_usuario, tu_equipo, simular_partido_func, jugo_usuario=False, goles_usuario_en_partido=None):
        print(f"\n--- RESULTADOS DE LA FECHA {self.fecha_actual}/{self.total_fechas} ---")
        # Emparejamos los equipos de a dos para simular enfrentamientos
        random.shuffle(self.equipos)
        nivel_rival_usuario = NIVEL_RIVAL_BASE  # Valor por defecto
        goles_usuario_registrados = 0

        # Resetear energía de la IA para que no jueguen siempre cansados (fix del 0-0)
        for eq in self.equipos:
            for j in eq.plantilla:
                if not j.es_usuario:
                    j.energia = 100
        
        for i in range(0, len(self.equipos), 2):
            eq1 = self.equipos[i]
            eq2 = self.equipos[i+1]
            
            # Definimos la dificultad del partido para cada equipo
            dificultad_1 = random.randint(30, 50)
            dificultad_2 = random.randint(30, 50)

            if eq1 == tu_equipo: nivel_rival_usuario = dificultad_2
            if eq2 == tu_equipo: nivel_rival_usuario = dificultad_1

            def simular_equipo(eq, dificultad, es_usuario_en_eq):
                nonlocal goles_usuario_registrados
                jugador_ia = next((j for j in eq.plantilla if not j.es_usuario), None)
                goles_ia, ev_ia = (simular_partido_func(jugador_ia, nivel_rival=dificultad) if jugador_ia else (0, []))

                goles_user = 0
                ev_user = []
                if es_usuario_en_eq and jugo_usuario:
                    if goles_usuario_en_partido is None:
                        goles_user, ev_user = simular_partido_func(jugador_usuario, nivel_rival=dificultad)
                    else:
                        goles_user = goles_usuario_en_partido
                        ev_user = []
                    goles_usuario_registrados = goles_user

                total = goles_ia + goles_user
                return total, goles_ia, goles_user, jugador_ia, ev_ia + ev_user

            g1, g1_ia, g1_user, ia1, ev1 = simular_equipo(eq1, dificultad_1, eq1 == tu_equipo)
            g2, g2_ia, g2_user, ia2, ev2 = simular_equipo(eq2, dificultad_2, eq2 == tu_equipo)

            print(f"{eq1.nombre} {g1} - {g2} {eq2.nombre}")
            # Resumen bajo resultado
            def resumen_line(eq, total_goles, goles_ia, goles_user, jugador_ref, ev_extra):
                partes = []
                if jugador_ref:
                    partes.append(f"{jugador_ref.nombre} {goles_ia} gol(es)")
                if eq == tu_equipo and jugo_usuario:
                    partes.append(f"{jugador_usuario.nombre} {goles_user} gol(es)")
                if not partes:
                    partes.append(f"sin figura ({total_goles} gol(es))")
                line = f"   - {eq.nombre}: " + " | ".join(partes) + f"  (Total {total_goles})"
                print(line)
                for ev in ev_extra:
                    print(f"      · {ev}")

            resumen_line(eq1, g1, g1_ia, g1_user, ia1, ev1)
            resumen_line(eq2, g2, g2_ia, g2_user, ia2, ev2)
            print("-" * 60)
            
            # Reparto de puntos
            if g1 > g2: 
                eq1.puntos += 3
                eq1.presupuesto += 50_000 # Ganado: sube valor bajo
                eq2.presupuesto -= 10_000 # Perdido: baja valor bajo
            elif g1 < g2: 
                eq2.puntos += 3
                eq2.presupuesto += 50_000
                eq1.presupuesto -= 10_000
            else:
                eq1.puntos += 1
                eq2.puntos += 1
                eq1.presupuesto += 10_000 # Empate: sube valor mínimo
                eq2.presupuesto += 10_000

        self.fecha_actual += 1
        return nivel_rival_usuario, goles_usuario_registrados

    def aplicar_premios_fin_temporada(self):
        ordenados = sorted(self.equipos, key=lambda x: x.puntos, reverse=True)
        campeon = ordenados[0]
        subcampeon = ordenados[1]
        ultimo = ordenados[-1]

        campeon.presupuesto += 1_000_000 # Campeón: sube alto
        subcampeon.presupuesto += 200_000 # Subcampeón: sube bajo
        ultimo.presupuesto -= 500_000 # Ultimo: baja alto

    def reiniciar_temporada(self):
        self.fecha_actual = 1
        for eq in self.equipos:
            eq.reset_stats()
            # Reiniciar goles de los jugadores rivales también
            for j in eq.plantilla:
                if not j.es_usuario:
                    j.finalizar_temporada()

    def gestionar_mercado_ia(self):
        # 1. Transferencias entre equipos IA
        # Los equipos con mucho dinero intentan robar estrellas de equipos con menos dinero
        equipos_ricos = sorted(self.equipos, key=lambda x: x.presupuesto, reverse=True)
        
        for comprador in equipos_ricos:
            if len(comprador.plantilla) >= 2: continue # Ya tiene plantel completo (usuario + estrella o 2 estrellas)
            
            # Buscar objetivo en otros equipos
            candidatos = []
            for vendedor in self.equipos:
                if vendedor == comprador: continue
                for j in vendedor.plantilla:
                    if not j.es_usuario and comprador.presupuesto >= j.valor_mercado:
                        candidatos.append((j, vendedor))
            
            if candidatos:
                # Compra uno al azar de los posibles
                jugador_obj, vendedor_obj = random.choice(candidatos)
                
                # Ejecutar transferencia
                comprador.presupuesto -= jugador_obj.valor_mercado
                vendedor_obj.presupuesto += jugador_obj.valor_mercado
                vendedor_obj.plantilla.remove(jugador_obj)
                comprador.agregar_jugador(jugador_obj)

        # 2. Rellenar huecos con canteranos
        nombres_pila = ["Juan", "Carlos", "Luis", "Pedro", "Miguel"]
        apellidos = ["Perez", "Gonzalez", "Rodriguez", "Lopez"]
        
        for eq in self.equipos:
            # Si el equipo se quedó sin estrella (menos de 2 jugadores si tiene usuario, o menos de 1 si no)
            # Simplificación: Cada equipo debe tener al menos 1 jugador IA.
            tiene_ia = any(not j.es_usuario for j in eq.plantilla)
            
            if not tiene_ia:
                nuevo = Jugador(f"{random.choice(nombres_pila)} {random.choice(apellidos)}", es_usuario=False)
                nuevo.edad = random.randint(17, 20)
                nuevo.valor_mercado = random.randint(30000, 100000)
                eq.agregar_jugador(nuevo)

    def gestionar_retiros_y_fichajes_ia(self):
        nombres_pila = ["Juan", "Carlos", "Luis", "Pedro", "Miguel", "Jorge"]
        apellidos = ["Perez", "Gonzalez", "Rodriguez", "Lopez", "Martinez"]

        for eq in self.equipos:
            # Buscamos al jugador IA (asumiendo que hay uno principal aparte del usuario si lo hubiera)
            jugador_ia = None
            for j in eq.plantilla:
                if not j.es_usuario:
                    jugador_ia = j
                    break
            
            if jugador_ia:
                # Chequeo retiro
                chance_retiro = 0
                if jugador_ia.edad >= 38: chance_retiro = 1.0
                elif jugador_ia.edad >= 34: chance_retiro = 0.2
                
                if random.random() < chance_retiro:
                    # Se retira
                    eq.plantilla.remove(jugador_ia)
                    # Club recibe mitad del valor por liberación contrato
                    eq.presupuesto += int(jugador_ia.valor_mercado / 2)
                    
                    # Cubrir hueco (Cantera/Nuevo fichaje)
                    nuevo = Jugador(f"{random.choice(nombres_pila)} {random.choice(apellidos)}", es_usuario=False)
                    nuevo.edad = random.randint(17, 21) # Joven promesa
                    eq.agregar_jugador(nuevo)
                    eq.presupuesto -= 100_000 # Costo operativo

    def ajustar_nivel_planteles(self, tabla_final):
        """
        Ajusta ligeramente la habilidad y valor de los jugadores IA según rendimiento
        de la temporada. Mejora a los de arriba, castiga a los de abajo.
        """
        total = len(tabla_final)
        for pos, eq in enumerate(tabla_final):
            # factor simple basado en posición
            if pos == 0:
                delta = random.randint(1, 2)
            elif pos == 1:
                delta = random.randint(0, 2)
            elif pos >= total - 2:
                delta = -random.randint(0, 2)
            else:
                delta = random.choice([-1, 0, 1])

            for j in eq.plantilla:
                if j.es_usuario:
                    continue
                j.habilidad = max(5, min(99, j.habilidad + delta))
                # Ajuste de valor de mercado moderado
                if delta > 0:
                    j.valor_mercado += max(1000, int(j.valor_mercado * 0.07))
                elif delta < 0:
                    j.valor_mercado = max(10000, j.valor_mercado - max(1000, int(j.valor_mercado * 0.05)))

    def obtener_tabla_posiciones(self):
        table = Table(title="Tabla de Posiciones")
        table.add_column("Pos", justify="right", style="cyan", no_wrap=True)
        table.add_column("Equipo", style="magenta")
        table.add_column("Puntos", justify="right", style="green")
        table.add_column("Presupuesto", justify="right", style="yellow")
        
        ordenados = sorted(self.equipos, key=lambda x: x.puntos, reverse=True)
        for i, eq in enumerate(ordenados):
            table.add_row(str(i+1), eq.nombre, str(eq.puntos), f"${eq.presupuesto:,}")
        return table

    def equipo_de(self, jugador):
        for eq in self.equipos:
            if jugador in eq.plantilla:
                return eq
        return None

    def ranking_goleadores(self):
        jugadores = []
        for eq in self.equipos:
            jugadores.extend(eq.plantilla)
        # Eliminamos duplicados por identidad
        ranking = sorted(list(set(jugadores)), key=lambda x: x.goles_totales, reverse=True)
        return ranking

    def obtener_tabla_goleadores(self, limite=10, resaltar_usuario=True):
        table = Table(title="Tabla de Goleadores")
        table.add_column("Jugador", style="yellow")
        table.add_column("Equipo", style="blue")
        table.add_column("Goles", justify="right", style="green")
        
        ranking = self.ranking_goleadores()
        for j in ranking[:limite]:
            equipo = self.equipo_de(j)
            tag_equipo = equipo.nombre if equipo else "Sin club"
            estilo = "bold green" if resaltar_usuario and j.es_usuario else "white"
            table.add_row(j.nombre, tag_equipo, str(j.goles_totales), style=estilo)
        return table

    def generar_ofertas(self, jugador, equipo_actual):
        # Ofertas basadas en presupuesto de los otros equipos y valor del jugador
        candidatos = []
        es_libre = (jugador.contrato == 0)
        
        for eq in self.equipos:
            # Si es libre, no importa el presupuesto de transferencia, solo salario (que no simulamos aun, asi que aceptan todos)
            # Si tiene contrato, deben poder pagar el pase
            if eq != equipo_actual:
                if es_libre or eq.presupuesto >= jugador.valor_mercado:
                    candidatos.append(eq)
        
        random.shuffle(candidatos)
        # Limitar cantidad
        cantidad = 0
        if jugador.valor_mercado >= 300000: cantidad = random.randint(2, 4)
        elif jugador.valor_mercado >= 100000: cantidad = random.randint(1, 3)
        else: cantidad = random.randint(0, 2)
        
        return candidatos[:cantidad]

    def ejecutar_fichaje_usuario(self, jugador, equipo_origen, equipo_destino, contrato=None):
        # 1. Transacción económica (Solo si tiene contrato)
        if jugador.contrato > 0:
            equipo_destino.presupuesto -= jugador.valor_mercado
            equipo_origen.presupuesto += jugador.valor_mercado
        
        # Renovamos contrato al fichar (Aleatorio 1-4 años)
        jugador.contrato = contrato if contrato else random.randint(1, 4)
        
        # 2. Transferencia física
        if jugador in equipo_origen.plantilla:
            equipo_origen.plantilla.remove(jugador)
        equipo_destino.agregar_jugador(jugador)
        
        # 3. Lógica de huecos (IA)
        # Equipo Origen (se quedó sin su estrella usuario): Sube uno de cantera
        nombres_pila = ["Juan", "Carlos", "Luis"]
        apellidos = ["Perez", "Gonzalez"]
        nuevo_canterano = Jugador(f"{random.choice(nombres_pila)} {random.choice(apellidos)}", es_usuario=False)
        nuevo_canterano.edad = random.randint(17, 20)
        equipo_origen.agregar_jugador(nuevo_canterano)
        
        # Equipo Destino (tiene usuario + su estrella anterior): Vende a su estrella anterior (sobrante)
        jugador_sobrante = None
        for j in equipo_destino.plantilla:
            if j != jugador:
                jugador_sobrante = j
                break
        
        if jugador_sobrante:
            equipo_destino.plantilla.remove(jugador_sobrante)
            # Se vende a "mitad de precio" al mercado (simulado)
            equipo_destino.presupuesto += int(jugador_sobrante.valor_mercado / 2)
