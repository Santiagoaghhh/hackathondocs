"""
Console notification dispatcher for MetroEye.
"""

import os
import textwrap
from datetime import datetime

try:
    from colorama import Back, Fore, Style, init
except Exception:
    class _Blank:
        RED = GREEN = YELLOW = BLUE = WHITE = BRIGHT = RESET_ALL = ""

    Fore = Back = Style = _Blank()

    def init(*args, **kwargs):
        return None

try:
    from utils.logger import logger
except Exception:
    from logger import logger

init(autoreset=True)

ACTION_LABELS = {
    "add_auxiliary": "DESPACHAR BUS AUXILIAR",
    "reduce_interval": "REDUCIR INTERVALO",
    "reroute_users": "REDIRIGIR USUARIOS",
    "monitor": "MONITOREAR",
}

URGENCY_COLORS = {
    "high": Fore.RED + Style.BRIGHT,
    "medium": Fore.YELLOW + Style.BRIGHT,
    "low": Fore.GREEN,
}

STATUS_COLORS = {
    "critical": Fore.RED + Style.BRIGHT,
    "warning": Fore.YELLOW + Style.BRIGHT,
    "normal": Fore.GREEN,
}


def dispatch(event: dict, decision: dict):
    _notify_operator(event, decision)
    _notify_user(event, decision)
    _maybe_send_sms(event, decision)


def _notify_operator(event: dict, decision: dict):
    urgency_color = URGENCY_COLORS.get(decision["urgency"], "")
    status_color = STATUS_COLORS.get(event["status"], "")
    action_label = ACTION_LABELS.get(decision["action"], decision["action"].upper())

    print("\n" + "=" * 72)
    print(f"{Back.BLUE}{Fore.WHITE}{Style.BRIGHT}  CENTRO DE CONTROL - METROLINEA BUCARAMANGA  {Style.RESET_ALL}")
    print("=" * 72)
    print(f"  Hora: {datetime.now().strftime('%H:%M:%S')} | Estacion: {event['stop']}")
    print(f"  Ruta: {event['route_id']} - {event['route_name']}")
    print(
        f"  Ocupacion: {event['count']} / {event['capacity']} personas - "
        f"{status_color}{event['occupancy_pct']}% ({event['status'].upper()}){Style.RESET_ALL}"
    )
    print("-" * 72)
    print(f"  {urgency_color}ACCION: {action_label}{Style.RESET_ALL}")
    print(f"  Razon: {decision['reason']}")
    print(f"  Urgencia: {urgency_color}{decision['urgency'].upper()}{Style.RESET_ALL}")
    print(f"  Fuente: {decision.get('source', 'agent')}")
    print("=" * 72 + "\n")


def _notify_user(event: dict, decision: dict):
    msg = decision.get("user_message", "Informacion de servicio actualizada.")
    timestamp = datetime.now().strftime("%H:%M")
    lines = textwrap.wrap(msg, width=43)[:2] or [""]
    while len(lines) < 2:
        lines.append("")

    print(f"{Fore.GREEN}+-----------------------------------------------+")
    print("| WhatsApp - MetrolineaBot                      |")
    print("|-----------------------------------------------|")
    for line in lines:
        print(f"| {line:<43} |")
    print(f"| {timestamp:>43} |")
    print(f"+-----------------------------------------------+{Style.RESET_ALL}\n")


def _maybe_send_sms(event: dict, decision: dict):
    sid = os.getenv("TWILIO_ACCOUNT_SID")
    token = os.getenv("TWILIO_AUTH_TOKEN")
    from_num = os.getenv("TWILIO_FROM")
    to_num = os.getenv("OPERATOR_PHONE")

    if not all([sid, token, from_num, to_num]):
        return

    try:
        from twilio.rest import Client

        client = Client(sid, token)
        body = (
            f"[MetroEye] Ruta {event['route_id']} - "
            f"{event['occupancy_pct']}% ocupacion. "
            f"Accion: {decision['action']}. {decision['reason']}"
        )
        client.messages.create(body=body, from_=from_num, to=to_num)
        logger.info(f"[notify] SMS enviado a {to_num}")
    except Exception as exc:
        logger.warning(f"[notify] SMS fallo: {exc}")
