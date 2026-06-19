"""
Terminal dashboard for MetroEye.
"""

try:
    from rich import box
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.text import Text
except Exception:
    Console = None

console = Console() if Console else None


def render(event: dict, decision: dict):
    if console is None:
        _render_plain(event, decision)
        return

    console.clear()
    _render_header()
    _render_occupancy(event)
    _render_decision(decision)
    _render_footer(event)


def _render_header():
    title = Text("MetroEye - Centro de Monitoreo Metrolinea", style="bold white on blue")
    console.print(Panel(title, box=box.DOUBLE))


def _render_occupancy(event: dict):
    status_style = {
        "normal": "bold green",
        "warning": "bold yellow",
        "critical": "bold red",
    }.get(event["status"], "white")

    table = Table(box=box.ROUNDED, show_header=False, padding=(0, 2))
    table.add_column("Campo", style="dim", width=20)
    table.add_column("Valor", style="white")
    table.add_row("Ruta", f"[cyan]{event['route_id']}[/cyan] - {event['route_name']}")
    table.add_row("Estacion", event["stop"])
    table.add_row(
        "Ocupacion",
        f"[{status_style}]{event['count']} / {event['capacity']} personas "
        f"({event['occupancy_pct']}%)[/{status_style}]",
    )
    table.add_row("Estado", f"[{status_style}]{event['status'].upper()}[/{status_style}]")
    table.add_row("Timestamp", event["timestamp"].replace("T", " "))
    table.add_row("Modo", "SIMULADO" if event.get("simulated") else "LIVE")
    table.add_row("Nivel", _occupancy_bar(event["occupancy_pct"]))
    console.print(Panel(table, title="Ocupacion Estacion", border_style="blue"))


def _render_decision(decision: dict):
    urgency_style = {
        "high": "bold red",
        "medium": "bold yellow",
        "low": "bold green",
    }.get(decision["urgency"], "white")

    table = Table(box=box.ROUNDED, show_header=False, padding=(0, 2))
    table.add_column("Campo", style="dim", width=20)
    table.add_column("Valor", style="white")
    table.add_row("Accion", f"[bold]{decision['action'].upper()}[/bold]")
    table.add_row("Razon", decision["reason"])
    table.add_row("Urgencia", f"[{urgency_style}]{decision['urgency'].upper()}[/{urgency_style}]")
    table.add_row("Fuente", decision.get("source", "agent"))
    table.add_row("Mensaje usuario", decision.get("user_message", "-"))
    console.print(Panel(table, title="Decision del Agente", border_style="magenta"))


def _render_footer(event: dict):
    console.print(
        f"[dim]Ruta alternativa: {event.get('alternative_route', 'N/A')} "
        f"| Frecuencia base: {event.get('frequency_min', '?')} min[/dim]"
    )


def _occupancy_bar(pct: float, width: int = 30) -> str:
    filled = min(int((pct / 100) * width), width)
    empty = width - filled
    color = "red" if pct >= 100 else "yellow" if pct >= 85 else "green"
    return f"[{color}]{'#' * filled}[/{color}]{'.' * empty}  {pct}%"


def _render_plain(event: dict, decision: dict):
    print("\n--- METROEYE DASHBOARD ---")
    print(f"Ruta: {event['route_id']} - {event['route_name']}")
    print(f"Estacion: {event['stop']}")
    print(f"Ocupacion: {event['count']} / {event['capacity']} ({event['occupancy_pct']}%)")
    print(f"Estado: {event['status'].upper()}")
    print(f"Decision: {decision['action'].upper()} [{decision['urgency'].upper()}]")
    print(f"Razon: {decision['reason']}")
    print("--------------------------\n")
