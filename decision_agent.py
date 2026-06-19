"""
Operational decision agent for MetroEye.

Uses Gemini when configured, and a deterministic fallback for reliable demos.
"""

import json
import os

try:
    from dotenv import load_dotenv
except Exception:
    def load_dotenv():
        return False

try:
    from agent.prompts import SYSTEM_PROMPT, build_user_prompt
except Exception:
    from prompts import SYSTEM_PROMPT, build_user_prompt

try:
    from utils.logger import logger
except Exception:
    from logger import logger

load_dotenv()


def decide(event: dict) -> dict:
    if not os.getenv("GOOGLE_API_KEY"):
        return _decide_rule_based(event)

    try:
        return _decide_with_gemini(event)
    except Exception as exc:
        logger.warning(f"[agent] Gemini unavailable ({exc}). Using rule-based fallback.")
        return _decide_rule_based(event)


def _decide_with_gemini(event: dict) -> dict:
    import google.generativeai as genai

    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY not set")

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(
        model_name=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
        system_instruction=SYSTEM_PROMPT,
    )

    response = model.generate_content(build_user_prompt(event))
    raw = response.text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1].removeprefix("json").strip()

    decision = json.loads(raw)
    decision["source"] = "gemini"
    return decision


def _decide_rule_based(event: dict) -> dict:
    pct = event["occupancy_pct"]
    route = event.get("route_id", "P10")
    alt = event.get("alternative_route")

    if pct >= 120:
        return {
            "action": "add_auxiliary",
            "reason": "Sobrecupo critico. Se requiere bus auxiliar inmediato.",
            "urgency": "high",
            "user_message": f"Ruta {route} con alta demanda. Bus auxiliar en camino.",
            "source": "rule_based",
        }

    if pct >= 100:
        return {
            "action": "reduce_interval",
            "reason": "Capacidad superada. Adelantar el siguiente despacho.",
            "urgency": "high",
            "user_message": f"Alta demanda en ruta {route}. El proximo bus llegara antes.",
            "source": "rule_based",
        }

    if pct >= 85:
        if alt:
            return {
                "action": "reroute_users",
                "reason": f"Cerca del limite. Ruta {alt} tiene mejor capacidad.",
                "urgency": "medium",
                "user_message": f"Considere tomar la ruta {alt}: menor espera ahora.",
                "source": "rule_based",
            }
        return {
            "action": "reduce_interval",
            "reason": "Ocupacion elevada. Conviene adelantar despacho.",
            "urgency": "medium",
            "user_message": f"Alta demanda en ruta {route}. Proximo bus en camino.",
            "source": "rule_based",
        }

    return {
        "action": "monitor",
        "reason": "Ocupacion dentro de parametros normales.",
        "urgency": "low",
        "user_message": f"Ruta {route} opera con normalidad.",
        "source": "rule_based",
    }
