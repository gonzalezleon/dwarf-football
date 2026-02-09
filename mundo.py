# mundo.py
import random
from jugador import Jugador, POSICIONES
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
        self.presupuesto = random.randint(1_000_000, 10_000_000)

    def agregar_jugador(self, jugador):
        jugador.equipo_actual = self
        self.plantilla.append(jugador)
    
    def reset_stats(self):
        self.puntos = 0
        self.goles_a_favor = 0

class Liga:
    def __init__(self, nombre_liga):
        self.nombre = nombre_liga
        self.equipos = []
        self.fecha_actual = 1
        self.total_fechas = TOTAL_FECHAS_DEFAULT  # 6 equipos -> 5 rivales x 2 (ida y vuelta) = 10 fechas
        self.eventos_mercado = []
        self.crear_estructura()
        self.requerimientos_posicion = {"GK": 1, "DEF": 2, "ATQ": 2}
        self.record_botin_goles = 0

    def preparar_equipo_usuario(self, equipo_usuario):
        """
        Ajusta el equipo del usuario para que tenga 4 jugadores y falte un ATQ.
        """
        atacantes = [j for j in equipo_usuario.plantilla if j.posicion == "ATQ"]
        if len(atacantes) > 1:
            # removemos el atacante más débil
            peor = min(atacantes, key=lambda x: x.habilidad)
            equipo_usuario.plantilla.remove(peor)
        # Si no tenía suficientes defensas o arquero por alguna razón, regeneramos hasta cumplir
        self.completar_posiciones(equipo_usuario, excluir_posicion="ATQ")
        self.recortar_excesos(equipo_usuario)

    def crear_estructura(self):
        nombres_clubes = ["Boca", "River", "Independiente", "Racing", "San Lorenzo", "Talleres"]
        for n in nombres_clubes:
            eq = Equipo(n)
            # 1 GK, 2 DEF, 2 ATQ
            eq.agregar_jugador(self.generar_jugador_posicion("GK"))
            for _ in range(2):
                eq.agregar_jugador(self.generar_jugador_posicion("DEF"))
            for _ in range(2):
                eq.agregar_jugador(self.generar_jugador_posicion("ATQ"))
            self.equipos.append(eq)

    # --- Generación de jugadores ---
    def _nombre_random(self):
        nombres_pila = ["Juan", "Carlos", "Luis", "Pedro", "Miguel", "Jorge", "Santiago", "Mateo", "Nicolas", "Diego", "Enzo", "Julian", "Federico", "Agustin", "Gonzalo", "Lucas", "Bruno", "Manuel", "Franco", "Federico"]
        apellidos = ["Perez", "Gonzalez", "Rodriguez", "Lopez", "Martinez", "Garcia", "Fernandez", "Torres", "Ramirez", "Diaz", "Romero", "Sosa", "Alvarez", "Vargas", "Castro", "Silva", "Mendez", "Ortiz", "Gutierrez", "Rojas", "Sanchez"]
        return f"{random.choice(nombres_pila)} {random.choice(apellidos)}"

    def generar_jugador_posicion(self, posicion, debutante=False):
        # Edades: debutante 17-19, regular 19-33
        edad = random.randint(17, 19) if debutante else random.randint(19, 33)
        # Habilidad por tiers
        roll = random.random()
        if debutante:
            if roll > 0.9:
                habilidad = random.randint(55, 69)
            elif roll > 0.5:
                habilidad = random.randint(45, 60)
            else:
                habilidad = random.randint(25, 50)
        else:
            if roll > 0.98:
                habilidad = random.randint(82, 90)
            elif roll > 0.9:
                habilidad = random.randint(70, 81)
            elif roll > 0.6:
                habilidad = random.randint(55, 69)
            elif roll > 0.3:
                habilidad = random.randint(45, 54)
            else:
                habilidad = random.randint(20, 44)
        contrato = random.randint(1, 4)
        jugador = Jugador(self._nombre_random(), es_usuario=False, posicion=posicion, edad=edad, habilidad=habilidad, contrato=contrato)
        return jugador

    def contar_posiciones(self, equipo):
        conteo = {"GK": 0, "DEF": 0, "ATQ": 0}
        for j in equipo.plantilla:
            conteo[j.posicion] = conteo.get(j.posicion, 0) + 1
        return conteo

    def completar_posiciones(self, equipo, excluir_posicion=None):
        conteo = self.contar_posiciones(equipo)
        for pos, req in self.requerimientos_posicion.items():
            if excluir_posicion and pos == excluir_posicion:
                continue
            while conteo.get(pos, 0) < req:
                equipo.agregar_jugador(self.generar_jugador_posicion(pos, debutante=True))
                conteo[pos] = conteo.get(pos, 0) + 1

    def recortar_excesos(self, equipo):
        conteo = self.contar_posiciones(equipo)
        for pos, req in self.requerimientos_posicion.items():
            while conteo.get(pos, 0) > req:
                sobrantes = [j for j in equipo.plantilla if j.posicion == pos and not j.es_usuario]
                if not sobrantes:
                    break
                peor = min(sobrantes, key=lambda x: x.habilidad)
                equipo.plantilla.remove(peor)
                conteo[pos] -= 1

    def mejor_por_posicion(self, equipo, posicion, excluir_usuario=False):
        candidatos = [j for j in equipo.plantilla if j.posicion == posicion]
        if excluir_usuario:
            candidatos = [j for j in candidatos if not j.es_usuario]
        if not candidatos:
            return None
        return max(candidatos, key=lambda x: x.habilidad)

    def mejor_general(self, equipo, excluir_usuario=False):
        candidatos = [j for j in equipo.plantilla if not (excluir_usuario and j.es_usuario)]
        if not candidatos:
            return None
        return max(candidatos, key=lambda x: x.habilidad)

    def simular_fecha(self, jugador_usuario, tu_equipo, simular_partido_func, jugo_usuario=False, goles_usuario_en_partido=None):
        print(f"\n--- RESULTADOS DE LA FECHA {self.fecha_actual}/{self.total_fechas} ---")
        # Emparejamos los equipos de a dos para simular enfrentamientos
        random.shuffle(self.equipos)
        nivel_rival_usuario = NIVEL_RIVAL_BASE  # Valor por defecto
        goles_usuario_registrados = 0

        # Resetear energía y procesar lesiones leves de la IA
        for eq in self.equipos:
            for j in eq.plantilla:
                if not j.es_usuario:
                    j.energia = 100
                    if j.dias_lesion > 0:
                        j.dias_consecutivos_lesionado += 1
                        j.dias_lesion = max(0, j.dias_lesion - 1)
                        j.aplicar_consecuencias_lesion()
                    else:
                        j.dias_consecutivos_lesionado = 0
        
        for i in range(0, len(self.equipos), 2):
            eq1 = self.equipos[i]
            eq2 = self.equipos[i+1]
            
            # --- CÁLCULO DE DIFICULTAD (BLOQUE DEFENSIVO) ---
            def calcular_nivel_defensivo(equipo):
                # Filtramos a los 3 que defienden: 1 Arquero y 2 Defensas
                bloque_atras = [j for j in equipo.plantilla if j.posicion in ["GK", "DEF"]]
                
                if not bloque_atras:
                    return 35  # Valor base por seguridad
                
                # Promedio directo de la habilidad de esos 3 jugadores
                promedio = sum(j.habilidad for j in bloque_atras) / len(bloque_atras)
                
                # Limitamos entre 20 y 85 para que siempre sea un reto equilibrado
                return max(20, min(85, promedio))

            # La dificultad que enfrenta eq1 es la defensa de eq2
            dificultad_1 = calcular_nivel_defensivo(eq2)
            # La dificultad que enfrenta eq2 es la defensa de eq1
            dificultad_2 = calcular_nivel_defensivo(eq1)

            # Asignamos el nivel del rival si el usuario está jugando
            if eq1 == tu_equipo: nivel_rival_usuario = dificultad_2
            if eq2 == tu_equipo: nivel_rival_usuario = dificultad_1

            # --- SIMULACIÓN DE CADA EQUIPO ---
            def simular_equipo(eq, dificultad, es_usuario_en_eq):
                nonlocal goles_usuario_registrados
                # Buscamos a los 2 mejores delanteros del equipo
                atacantes = [j for j in eq.plantilla if j.posicion == "ATQ" and not (j.es_usuario and es_usuario_en_eq)]
                atacantes = sorted(atacantes, key=lambda x: x.habilidad, reverse=True)[:2]
                goles_ias = []
                eventos = []
                
                # Cada delantero intenta marcar contra la dificultad calculada
                for at in atacantes:
                    g, ev = simular_partido_func(at, nivel_rival=dificultad)
                    goles_ias.append((at, g))
                    eventos.extend(ev)

                goles_user = 0
                ev_user = []
                # Si el usuario juega en este equipo, sumamos sus goles
                if es_usuario_en_eq and jugo_usuario:
                    if goles_usuario_en_partido is None:
                        goles_user, ev_user = simular_partido_func(jugador_usuario, nivel_rival=dificultad)
                    else:
                        goles_user = goles_usuario_en_partido
                    goles_usuario_registrados = goles_user

                total = goles_user + sum(g for _, g in goles_ias)
                eventos.extend(ev_user)
                return total, goles_ias, goles_user, eventos

            # Ejecutamos la simulación con los goles ya calculados por defensa
            g1, g1_ias, g1_user, ev1 = simular_equipo(eq1, dificultad_1, eq1 == tu_equipo)
            g2, g2_ias, g2_user, ev2 = simular_equipo(eq2, dificultad_2, eq2 == tu_equipo)

            print(f"{eq1.nombre} {g1} - {g2} {eq2.nombre}")
            eq1.goles_a_favor += g1
            eq2.goles_a_favor += g2
            # Resumen bajo resultado
            def resumen_line(eq, total_goles, goles_ias, goles_user, ev_extra):
                partes = []
                for j, g in goles_ias:
                    partes.append(f"{j.nombre} {g} gol(es)")
                if eq == tu_equipo and jugo_usuario:
                    partes.append(f"{jugador_usuario.nombre} {goles_user} gol(es)")
                if not partes:
                    partes.append(f"sin figura ({total_goles} gol(es))")
                line = f"   - {eq.nombre}: " + " | ".join(partes) + f"  (Total {total_goles})"
                print(line)
                for ev in ev_extra:
                    print(f"      · {ev}")

            resumen_line(eq1, g1, g1_ias, g1_user, ev1)
            resumen_line(eq2, g2, g2_ias, g2_user, ev2)
            print("-" * 60)
            
            # Reparto de puntos
            if g1 > g2: 
                eq1.puntos += 3
                eq1.presupuesto += 250_000 # Ganado: sube valor bajo
                eq2.presupuesto -= 50_000 # Perdido: baja valor bajo
            elif g1 < g2: 
                eq2.puntos += 3
                eq2.presupuesto += 250_000
                eq1.presupuesto -= 50_000
            else:
                eq1.puntos += 1
                eq2.puntos += 1
                eq1.presupuesto += 100_000 # Empate: sube valor mínimo
                eq2.presupuesto += 100_000

        self.fecha_actual += 1
        return nivel_rival_usuario, goles_usuario_registrados

    def aplicar_premios_fin_temporada(self):
        ordenados = sorted(self.equipos, key=lambda x: x.puntos, reverse=True)
        campeon = ordenados[0]
        subcampeon = ordenados[1]
        ultimo = ordenados[-1]

        campeon.presupuesto += 2_000_000 # Campeón: sube alto
        subcampeon.presupuesto += 500_000 # Subcampeón: sube bajo
        ultimo.presupuesto -= 500_000 # Ultimo: baja alto

    def reiniciar_temporada(self):
        self.fecha_actual = 1
        self.eventos_mercado = []
        for eq in self.equipos:
            eq.reset_stats()
            # Reiniciar goles de los jugadores rivales también
            for j in eq.plantilla:
                if not j.es_usuario:
                    j.finalizar_temporada()
                    j.dias_lesion = 0
                    j.dias_consecutivos_lesionado = 0
            self.recortar_excesos(eq)

    def gestionar_mercado_ia(self):
        """
        Mercado en fases para evitar cascadas:
        1) Evaluación: cada equipo detecta si quiere mejorar una posición (solo una por mercado) o si tiene huecos.
        2) Intenciones: compradores eligen un objetivo concreto si lo pueden pagar.
        3) Ejecución: se concretan transferencias únicas. Cada jugador y cada equipo participan una vez por posición.
        4) Cantera: al final, solo para cubrir huecos restantes.
        """
        posiciones = ["GK", "DEF", "ATQ"]
        intenciones = []  # (comprador, pos, objetivo, vendedor)
        usados_jugadores = set()
        operaciones_por_equipo_pos = set()

        # Fase 1: evaluación e intención de compra (una por equipo)
        compradores = sorted(self.equipos, key=lambda x: x.presupuesto, reverse=True)
        for comprador in compradores:
            for pos in posiciones:
                # ya intentó en esta posición
                if (comprador.nombre, pos) in operaciones_por_equipo_pos:
                    continue
                propios = [j for j in comprador.plantilla if j.posicion == pos and not j.es_usuario]
                if len(propios) < self.requerimientos_posicion[pos]:
                    # hueco: intentará comprar si puede pagar alguien decente, sino cantera luego
                    peor_prop = None
                else:
                    peor_prop = min(propios, key=lambda x: x.habilidad)
                # buscar mejor candidato
                candidato = None
                vendedor_cand = None
                mejor_mejora = 3  # gap mínimo
                for vendedor in self.equipos:
                    if vendedor == comprador:
                        continue
                    disponibles = [j for j in vendedor.plantilla if j.posicion == pos and not j.es_usuario]
                    # mantener requisitos del vendedor
                    if len(disponibles) <= self.requerimientos_posicion[pos] - 1:
                        continue
                    for jug in disponibles:
                        if jug in usados_jugadores:
                            continue
                        mejora = jug.habilidad - (peor_prop.habilidad if peor_prop else 0)
                        if mejora >= mejor_mejora and comprador.presupuesto >= jug.valor_mercado:
                            if candidato is None or jug.habilidad > candidato.habilidad:
                                candidato = jug
                                vendedor_cand = vendedor
                if candidato:
                    intenciones.append((comprador, pos, candidato, vendedor_cand, peor_prop))
                    operaciones_por_equipo_pos.add((comprador.nombre, pos))
                    usados_jugadores.add(candidato)
                # si no encontró mejora, no hace nada ahora (podría cantera al final si hay hueco)

        # Fase 3: ejecución de intenciones (sin cascada)
        for comprador, pos, jugador_obj, vendedor, peor_prop in intenciones:
            if jugador_obj not in vendedor.plantilla:
                continue  # invalidado
            if comprador.presupuesto < jugador_obj.valor_mercado:
                continue
            # evitar doble operación de un mismo jugador
            vendedor.plantilla.remove(jugador_obj)
            comprador.plantilla.append(jugador_obj)
            jugador_obj.equipo_actual = comprador
            comprador.presupuesto -= jugador_obj.valor_mercado
            vendedor.presupuesto += jugador_obj.valor_mercado
            # si había peor_prop definido y sobrante, lo liberamos (venta afuera del sistema)
            if peor_prop and peor_prop in comprador.plantilla:
                comprador.plantilla.remove(peor_prop)
                comprador.presupuesto += int(peor_prop.valor_mercado / 2)
            self.eventos_mercado.append(f"{jugador_obj.nombre} [{pos}] ({vendedor.nombre} -> {comprador.nombre})")

        # Fase 4: cantera solo para huecos pendientes
        for eq in self.equipos:
            for pos in posiciones:
                conteo = self.contar_posiciones(eq)[pos]
                while conteo < self.requerimientos_posicion[pos]:
                    can = self.generar_jugador_posicion(pos, debutante=True)
                    eq.agregar_jugador(can)
                    self.eventos_mercado.append(f"{can.nombre} [{pos}] (ascendido de la cantera a {eq.nombre})")
                    conteo += 1
            self.recortar_excesos(eq)

    def gestionar_retiros_y_fichajes_ia(self):
        for eq in self.equipos:
            retirados = []
            for j in list(eq.plantilla):
                if j.es_usuario:
                    continue
                chance_retiro = 0
                if j.edad >= 38: chance_retiro = 1.0
                elif j.edad >= 35: chance_retiro = 0.40
                elif j.edad >= 33: chance_retiro = 0.15
                if random.random() < chance_retiro:
                    j.estado = "retirado"
                    retirados.append(j)
                    eq.presupuesto += int(j.valor_mercado / 2)
            for r in retirados:
                eq.plantilla.remove(r)
                self.eventos_mercado.append(f"{r.nombre} [{r.posicion}] se retiró ({eq.nombre})")
                # Rellenar con canterano misma posición
                can = self.generar_jugador_posicion(r.posicion, debutante=True)
                eq.agregar_jugador(can)
                self.eventos_mercado.append(f"{can.nombre} [{r.posicion}] (ascendido de la cantera a {eq.nombre})")
                self.recortar_excesos(eq)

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
        table.add_column("GF", justify="right", style="green")
        table.add_column("Plantel", justify="right", style="blue")
        
        ordenados = sorted(self.equipos, key=lambda x: (-x.puntos, -x.goles_a_favor, x.nombre))
        for i, eq in enumerate(ordenados):
            table.add_row(str(i+1), eq.nombre, str(eq.puntos), f"${eq.presupuesto:,}", str(eq.goles_a_favor), str(len(eq.plantilla)))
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
        return list(set(jugadores))

    def obtener_tabla_goleadores(self, limite=5, resaltar_usuario=True, incluir_usuario=True, usuario=None):
        table = Table(title="Tabla de Goleadores")
        table.add_column("Jugador", style="yellow")
        table.add_column("Equipo", style="blue")
        table.add_column("Goles", justify="right", style="green")
        
        ranking = self.ranking_goleadores()
        # Orden: goles desc, nombre asc
        ranking = sorted(ranking, key=lambda x: (-x.goles_totales, x.nombre))
        top = ranking[:limite]
        if incluir_usuario and usuario and usuario not in top:
            top = top[:-1] + [usuario] if len(top) == limite else top + [usuario]
            top = sorted(top, key=lambda x: (-x.goles_totales, x.nombre))
        for j in top[:limite]:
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
        
        # Renovamos contrato al fichar (Aleatorio 1-3 años)
        jugador.contrato = contrato if contrato else random.randint(1, 3)
        
        # 2. Transferencia física
        if jugador in equipo_origen.plantilla:
            equipo_origen.plantilla.remove(jugador)
        equipo_destino.agregar_jugador(jugador)
        
        # 3. Lógica de huecos (IA)
        # Equipo Origen (se quedó sin su estrella usuario): Sube uno de cantera
        nombres_pila = ["Juan", "Carlos", "Luis", "Pedro", "Miguel", "Jorge", "Santiago", "Mateo", "Nicolas", "Diego", "Enzo", "Julian", "Federico", "Agustin", "Gonzalo", "Lucas", "Bruno", "Manuel", "Franco", "Federico"]
        apellidos = ["Perez", "Gonzalez", "Rodriguez", "Lopez", "Martinez", "Garcia", "Fernandez", "Torres", "Ramirez", "Diaz", "Romero", "Sosa", "Alvarez", "Vargas", "Castro", "Silva", "Mendez", "Ortiz", "Gutierrez", "Rojas", "Sanchez"]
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
        
        # Evento de mercado
        self.eventos_mercado.append(f"{jugador.nombre} [{jugador.posicion}] ({equipo_origen.nombre} -> {equipo_destino.nombre})")
