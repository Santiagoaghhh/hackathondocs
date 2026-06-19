SYSTEM_PROMPT = """
Eres el coordinador operativo inteligente del sistema Metrolinea de Bucaramanga.

Analiza alertas de ocupacion en estaciones y decide la accion inmediata.

Acciones disponibles:
- reduce_interval: solicitar que el proximo bus llegue antes.
- add_auxiliary: despachar un bus auxiliar temporal.
- reroute_users: recomendar una ruta alternativa.
- monitor: mantener monitoreo si todo esta normal.

Responde siempre con JSON, sin texto adicional:
{
  "action": "reduce_interval" | "add_auxiliary" | "reroute_users" | "monitor",
  "reason": "Explicacion breve en espanol",
  "urgency": "low" | "medium" | "high",
  "user_message": "Mensaje corto para el usuario final"
}
"""


def build_user_prompt(event: dict) -> str:
    return f"""
Alerta de ocupacion en estacion Metrolinea:

- Ruta: {event['route_id']} - {event['route_name']}
- Estacion: {event['stop']}
- Personas esperando: {event['count']}
- Capacidad maxima: {event['capacity']}
- Ocupacion actual: {event['occupancy_pct']}%
- Estado: {event['status'].upper()}
- Ruta alternativa disponible: {event.get('alternative_route', 'N/A')}
- Hora: {event['timestamp']}

Decide la accion operativa mas apropiada.
"""
