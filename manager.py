import sys
import random
from jugador import Jugador
from partido import simular_partido
from mundo import Liga
from rich import print
from rich.console import Console
from rich.panel import Panel

console = Console()

def menu_principal():
    console.print(Panel("[bold green]DWARF FOOTBALL[/bold green]", subtitle="Simulador de futbol"))
    liga = Liga("Superliga")
    nombre = console.input("[bold]Tu nombre:[/bold] ")
    p = Jugador(nombre, es_usuario=True)
    
    # Te asignamos a un equipo al azar
    tu_equipo = random.choice(liga.equipos)
    tu_equipo.agregar_jugador(p)
    console.print(f"[bold cyan]¡{tu_equipo.nombre} te ha fichado![/bold cyan]")

    dias_semana = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
    dia_idx = 0 # 0 es Lunes
    anio_actual = 2026 # Inicio carrera
    
    p.actualizar_historial(tu_equipo.nombre, anio_actual)

    # --- BUCLE DE CARRERA (AÑOS) ---
    while True:
        # --- BUCLE DE TEMPORADA (SEMANAS) ---
        while liga.fecha_actual <= liga.total_fechas:
            console.clear() # Limpiar pantalla para efecto de aplicación
            es_dia_partido = (dia_idx == 6) # Domingo
            nombre_dia = dias_semana[dia_idx]

            p.mostrar_stats(tu_equipo.nombre, anio_actual)
            console.print(f"[italic]Día: {nombre_dia} | Fecha Liga: {liga.fecha_actual}/{liga.total_fechas}[/italic]")
            
            if not es_dia_partido:
                console.print("1. Entrenar (Sube habilidad, baja energía)")
                console.print("2. Descansar (Recupera energía)")
                console.print("3. Ver Tabla de Posiciones")
                console.print("4. Ver Goleadores")
                console.print("5. Ver Estadísticas Personales")
                console.print("6. Ver Palmarés de Clubes")
                console.print("7. Retirarse del fútbol")
            else:
                console.print("[bold yellow]--- ¡ES DÍA DE PARTIDO! ---[/bold yellow]")
                console.print("1. Jugar Partido")
                console.print("2. No jugar (Simular desde la banca)")
                console.print("3. Ver Tabla de Posiciones")
                console.print("4. Ver Goleadores")
                console.print("5. Ver Estadísticas Personales")
                console.print("6. Ver Palmarés de Clubes")
                console.print("7. Retirarse del fútbol")
            
            op = console.input("[bold]>>[/bold] ")

            # Lógica diaria de lesiones (Consecuencias)
            if p.dias_lesion > 0:
                p.dias_consecutivos_lesionado += 1
                if p.aplicar_consecuencias_lesion():
                    console.print("[bold red]¡Tu lesión ha empeorado y has perdido habilidad![/bold red]")
                    console.input("Presiona Enter...")
            else:
                p.dias_consecutivos_lesionado = 0

            # Lógica para días de semana (Lunes-Sábado)
            if not es_dia_partido:
                if op == "1":
                    if p.dias_lesion > 0: 
                        console.print("[red]No podés entrenar lesionado.[/red]")
                    else:
                        # Balance de entrenamiento: Cuanto más crack, más difícil mejorar
                        # Curva: 100% chance en nivel 15, 5% chance en nivel 99
                        chance_mejora = max(0.05, 1.0 - (p.habilidad - 15) / 85)
                        
                        if random.random() < chance_mejora:
                            p.habilidad += 1
                            console.print("[green]¡Buen entrenamiento! Tu habilidad subió.[/green]")
                        else:
                            console.print("[yellow]Entrenamiento duro, pero no aprendiste nada nuevo hoy.[/yellow]")
                        
                        p.energia -= 15
                        if p.check_lesion(): console.print("[bold red]¡Te lesionaste entrenando![/bold red]")
                        console.input("\n[italic]Presiona Enter para continuar...[/italic]")
                        dia_idx += 1 
                
                elif op == "2":
                    p.energia = min(100, p.energia + 20)
                    if p.dias_lesion > 0: p.dias_lesion -= 1
                    console.print("[blue]Descansaste y recuperaste energías.[/blue]")
                    console.input("\n[italic]Presiona Enter para continuar...[/italic]")
                    dia_idx += 1

            # Lógica para Domingo (Partido)
            else:
                if op == "1": # Jugar
                    if p.dias_lesion > 1:
                        console.print(f"[bold red]Estás lesionado ({p.dias_lesion} días). El médico no te deja jugar.[/bold red]")
                    else:
                        if p.dias_lesion == 1:
                            console.print("[bold yellow]¡ADVERTENCIA! Tienes una molestia. Riesgo alto de lesión grave.[/bold yellow]")
                            confirm = console.input("¿Jugar igual? (s/n): ")
                            if confirm.lower() != 's':
                                continue # Vuelve al menú

                        goles_usuario = simular_partido(p, nivel_rival=40) 
                        liga.simular_fecha(p, tu_equipo, simular_partido, goles_usuario_en_partido=goles_usuario, jugo_usuario=True)
                        p.actualizar_valor_partido(goles_usuario)
                        console.input("\n[italic]Presiona Enter para continuar...[/italic]")
                        dia_idx = 0 
                
                elif op == "2": # No jugar
                    console.print("Decidiste no jugar hoy. Ves el partido desde la grada.")
                    if p.dias_lesion > 0: p.dias_lesion -= 1
                    p.energia = min(100, p.energia + 20)
                    liga.simular_fecha(p, tu_equipo, simular_partido, jugo_usuario=False)
                    console.input("\n[italic]Presiona Enter para continuar...[/italic]")
                    dia_idx = 0

            # Opciones comunes
            if op == "3" or (es_dia_partido and op == "3"):
                console.print(liga.obtener_tabla_posiciones())
                console.input("\n[italic]Presiona Enter para continuar...[/italic]")

            elif op == "4" or (es_dia_partido and op == "4"):
                tabla_gol = liga.obtener_tabla_goleadores()
                todos = [p]
                for eq in liga.equipos:
                    todos.extend(eq.plantilla)
                ranking = sorted(list(set(todos)), key=lambda x: x.goles_totales, reverse=True)
                for i, j in enumerate(ranking[:10]):
                    tag = "(VOS)" if j.es_usuario else f"({next(e.nombre for e in liga.equipos if j in e.plantilla)})"
                    estilo = "bold green" if j.es_usuario else "white"
                    tabla_gol.add_row(j.nombre, tag, str(j.goles_totales), style=estilo)
                console.print(tabla_gol)
                console.input("\n[italic]Presiona Enter para continuar...[/italic]")
            
            elif op == "5" or (es_dia_partido and op == "5"):
                p.mostrar_estadisticas_carrera()
                console.input("\n[italic]Presiona Enter para continuar...[/italic]")

            elif op == "6" or (es_dia_partido and op == "6"):
                console.print("\n--- PALMARÉS HISTÓRICO ---")
                historico = sorted(liga.equipos, key=lambda x: x.titulos, reverse=True)
                for eq in historico:
                    console.print(f"{eq.nombre}: {eq.titulos} títulos")
                console.input("\n[italic]Presiona Enter para continuar...[/italic]")

            elif op == "7" or (es_dia_partido and op == "7"):
                console.print("¿Seguro que quieres retirarte? (s/n)")
                if console.input(">> ").lower() == "s":
                    mostrar_resumen_retiro(p)
                    sys.exit()

        # --- FIN DE TEMPORADA ---
        console.clear()
        console.print(Panel("[bold gold1]!!! FINAL DE LA TEMPORADA !!![/bold gold1]"))

        # 1. Determinar Campeón
        tabla_final = sorted(liga.equipos, key=lambda x: x.puntos, reverse=True)
        campeon = tabla_final[0]
        campeon.titulos += 1
        console.print(f"\nEL CAMPEÓN ES: [bold gold1]{campeon.nombre.upper()}!![/bold gold1]")
        
        if campeon == tu_equipo:
            console.print("[bold green]¡FELICIDADES! ¡TU EQUIPO HA GANADO LA LIGA![/bold green]")
            p.titulos_liga += 1
        
        liga.aplicar_premios_fin_temporada()
        
        # 2. Determinar Goleador
        todos_jugadores = [p]
        for eq in liga.equipos: todos_jugadores.extend(eq.plantilla)
        max_goleador = sorted(list(set(todos_jugadores)), key=lambda x: x.goles_totales, reverse=True)[0]
        
        console.print(f"BOTÍN DE ORO: [bold cyan]{max_goleador.nombre}[/bold cyan] ({max_goleador.goles_totales} goles)")
        if max_goleador == p:
            console.print("[bold gold1]¡HAS GANADO EL BOTÍN DE ORO![/bold gold1]")
            p.titulos_goleador += 1

        # 3. Chequeo de Retiro Obligatorio
        gano_liga = (campeon == tu_equipo)
        gano_botin = (max_goleador == p)
        
        if p.edad >= 38:
            console.print("\nHas llegado a los 38 años. Tu cuerpo ya no responde igual.")
            console.print("Es hora de colgar los botines.")
            mostrar_resumen_retiro(p)
            break
        
        # 4. Opción de continuar
        while True:
            console.print("\n[bold]RESUMEN DE TEMPORADA[/bold]")
            console.print("1. Ver Tabla Final")
            console.print("2. Ver Goleadores Finales")
            console.print("3. Continuar a siguiente temporada")
            console.print("4. Retirarse")
            
            op_fin = console.input(">> ")
            
            if op_fin == "1":
                console.print(liga.obtener_tabla_posiciones())
            elif op_fin == "2":
                # Reconstruimos tabla goleadores simple
                # Ahora usamos goles_totales porque AUN NO llamamos a finalizar_temporada
                ranking = sorted(list(set(todos_jugadores)), key=lambda x: x.goles_totales, reverse=True)
                tabla_gol = liga.obtener_tabla_goleadores()
                for j in ranking[:10]:
                    estilo = "bold green" if j.es_usuario else "white"
                    tabla_gol.add_row(j.nombre, str(j.goles_totales), style=estilo)
                console.print(tabla_gol)
                
            elif op_fin == "3":
                # AQUI procesamos el cierre de temporada
                p.finalizar_temporada(gano_liga, gano_botin, anio_actual)
                
                console.print("\n[bold blue]Simulando vacaciones (60 días)...[/bold blue]")
                # Recuperación de vacaciones
                p.energia = 100
                p.dias_lesion = max(0, p.dias_lesion - 60)
                
                # Reinicio de temporada y gestión IA
                liga.reiniciar_temporada()
                liga.gestionar_retiros_y_fichajes_ia()
                liga.gestionar_mercado_ia() # Mercado entre IAs
                anio_actual += 1
                
                # --- MERCADO DE PASES ---
                subtitulo = f"Valor: ${p.valor_mercado:,} | Contrato: {'LIBRE' if p.contrato == 0 else str(p.contrato) + ' años'}"
                console.print(Panel("[bold green]MERCADO DE PASES[/bold green]", subtitle=subtitulo))
                ofertas = liga.generar_ofertas(p, tu_equipo)
                
                if not ofertas:
                    console.print("[italic]No llegaron ofertas formales por tu pase este año.[/italic]")
                    if p.contrato == 0:
                        console.print(f"El {tu_equipo.nombre} te ofrece renovar.")
                        if console.input("¿Aceptar renovación? (s/n): ").lower() == 's':
                            p.contrato = random.randint(1, 4)
                            console.print(f"¡Contrato renovado por {p.contrato} años!")
                        else:
                            console.print("Te quedas libre (pero sigues en el club por mecánica de juego hasta recibir oferta).")
                            p.contrato = 1 # Renovación forzada corta para no romper el juego
                    else:
                        console.print(f"Te quedas en {tu_equipo.nombre} cumpliendo tu contrato ({p.contrato} años restantes).")
                else:
                    console.print(f"Has recibido {len(ofertas)} ofertas de transferencia:")
                    for i, of in enumerate(ofertas):
                        console.print(f"{i+1}. {of.nombre}")
                    
                    opcion_quedarse = f"Rechazar todo y quedarse en {tu_equipo.nombre}"
                    if p.contrato == 0: opcion_quedarse += " (Negociar Renovación)"
                    else: opcion_quedarse += f" (Contrato vigente: {p.contrato} años)"
                    
                    console.print(f"{len(ofertas)+1}. {opcion_quedarse}")
                    
                    while True:
                        op_mercado = console.input("[bold]Elige una opción >>[/bold] ")
                        if op_mercado.isdigit():
                            idx = int(op_mercado) - 1
                            if 0 <= idx < len(ofertas):
                                nuevo_equipo = ofertas[idx]
                                liga.ejecutar_fichaje_usuario(p, tu_equipo, nuevo_equipo)
                                tu_equipo = nuevo_equipo
                                p.actualizar_historial(tu_equipo.nombre, anio_actual)
                                console.print(f"[bold cyan]¡TRASPASO COMPLETADO! Ahora juegas para {tu_equipo.nombre}[/bold cyan]")
                                break
                            elif idx == len(ofertas):
                                if p.contrato == 0:
                                    console.print(f"Decidiste negociar con {tu_equipo.nombre}.")
                                    p.contrato = random.randint(1, 4)
                                    console.print(f"Renovaste por {p.contrato} años.")
                                else:
                                    console.print(f"Decidiste cumplir tu contrato con {tu_equipo.nombre}.")
                                    # No se reinicia el contrato, sigue su curso
                                break
                        console.print("[red]Opción inválida.[/red]")

                console.input("\n[italic]Presiona Enter para comenzar la pretemporada...[/italic]")
                break
            elif op_fin == "4":
                mostrar_resumen_retiro(p)
                sys.exit()

def mostrar_resumen_retiro(p):
    contenido = f"""
Nombre: {p.nombre}
Edad de retiro: {p.edad} años
Temporadas jugadas: {p.temporadas_jugadas}
Goles totales: {p.goles_carrera}
Títulos de Liga: {p.titulos_liga}
Botines de Oro: {p.titulos_goleador}
Valor Final: ${p.valor_mercado:,}
"""
    console.print(Panel(contenido, title="[bold gold1]LEYENDA DEL FÚTBOL[/bold gold1]", subtitle="Gracias por jugar"))

if __name__ == "__main__":
    menu_principal()