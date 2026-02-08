from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


def mostrar_header():
    console.print(Panel("[bold green]DWARF FOOTBALL[/bold green]", subtitle="Simulador de futbol"))


def mostrar_fichaje(nombre_equipo):
    console.print(f"[bold cyan]¡{nombre_equipo} te ha fichado![/bold cyan]")


def mostrar_stats_jugador(jugador, nombre_equipo, anio_actual):
    estado_salud = (
        f"[bold red]LESIONADO ({jugador.dias_lesion} días)[/bold red]"
        if jugador.dias_lesion > 0
        else "[green]Saludable[/green]"
    )
    contrato_str = f"{jugador.contrato} años" if jugador.contrato > 0 else "[bold yellow]LIBRE[/bold yellow]"
    contenido = f"""
Equipo: [bold magenta]{nombre_equipo}[/bold magenta]
Edad: {jugador.edad} | Año: {anio_actual}
Habilidad: [bold cyan]{jugador.habilidad}[/bold cyan] | Energía: [bold yellow]{jugador.energia}%[/bold yellow]
Estado: {estado_salud}
Contrato: {contrato_str}
Goles Actuales: {jugador.goles_totales}
"""
    console.print(Panel(contenido, title=f"[bold]{jugador.nombre.upper()}[/bold]", expand=False))


def mostrar_estadisticas_carrera(jugador):
    historial_str = ""
    if not jugador.historial_equipos:
        historial_str = "Debutante"
    else:
        for h in jugador.historial_equipos:
            fin = h["fin"] if h["fin"] != "Actual" else "Presente"
            historial_str += f"{h['equipo']} ({h['inicio']} - {fin})\n"

    contenido = f"""
Goles Carrera: {jugador.goles_carrera}
Títulos de Liga: {jugador.titulos_liga}
Botines de Oro: {jugador.titulos_goleador}
Valor de Mercado: [bold green]${jugador.valor_mercado:,}[/bold green]
Récord Goles en una Temp: {jugador.record_goles_temporada} ({jugador.record_goles_anio})

[bold]Historial de Clubes:[/bold]
{historial_str}
"""
    console.print(Panel(contenido, title="[bold gold1]ESTADÍSTICAS DE CARRERA[/bold gold1]", expand=False))


def mostrar_palmares(liga):
    console.print("\n--- PALMARÉS HISTÓRICO ---")
    historico = sorted(liga.equipos, key=lambda x: x.titulos, reverse=True)
    for eq in historico:
        console.print(f"{eq.nombre}: {eq.titulos} títulos")


def mostrar_tabla(table):
    console.print(table)


def mostrar_panel_fin_temporada():
    console.print(Panel("[bold gold1]!!! FINAL DE LA TEMPORADA !!![/bold gold1]"))


def mostrar_resumen_retiro(jugador):
    contenido = f"""
Nombre: {jugador.nombre}
Edad de retiro: {jugador.edad} años
Temporadas jugadas: {jugador.temporadas_jugadas}
Goles totales: {jugador.goles_carrera}
Títulos de Liga: {jugador.titulos_liga}
Botines de Oro: {jugador.titulos_goleador}
Valor Final: ${jugador.valor_mercado:,}
"""
    console.print(Panel(contenido, title="[bold gold1]LEYENDA DEL FÚTBOL[/bold gold1]", subtitle="Gracias por jugar"))
