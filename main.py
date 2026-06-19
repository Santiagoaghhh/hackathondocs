"""
MetroEye CLI entrypoint.

Examples:
  python main.py --demo
  python main.py --image data/samples/stop_01.jpg --route P10
"""

import argparse
import time

from alert_handler import dispatch
from app import render
from counter import build_event, simulate_frame
from decision_agent import decide

DEMO_SCENARIOS = [
    {"route": "P10", "stop": "Estacion Provenza", "count": 24, "label": "Normal"},
    {"route": "RD15", "stop": "Estacion Real de Minas", "count": 40, "label": "Warning"},
    {"route": "T5", "stop": "Estacion UIS", "count": 61, "label": "Critical"},
]


def run_pipeline(event: dict, show_dashboard: bool = True, notify: bool = True) -> dict:
    decision = decide(event)
    if show_dashboard:
        render(event, decision)
    if notify:
        dispatch(event, decision)
    return decision


def run_demo(delay: float):
    print("\nMetroEye demo: vision -> agent -> operator alert -> user notification")
    print("Reto 2: Reinventando la Experiencia Metrolinea\n")

    for index, scenario in enumerate(DEMO_SCENARIOS, start=1):
        print(f"\n>>> Escenario {index}/3: {scenario['label']}")
        event = simulate_frame(
            route_id=scenario["route"],
            count=scenario["count"],
        )
        event["stop"] = scenario["stop"]
        run_pipeline(event)
        if index < len(DEMO_SCENARIOS) and delay:
            time.sleep(delay)


def parse_args():
    parser = argparse.ArgumentParser(description="MetroEye hackathon demo")
    parser.add_argument("--demo", action="store_true", help="Run 3 scripted pitch scenarios")
    parser.add_argument("--image", help="Image path for a single run")
    parser.add_argument("--route", default="P10", help="Route id: P10, RD15, M30, T5")
    parser.add_argument("--count", type=int, help="Override person count for testing")
    parser.add_argument("--stop", default="Estacion Provenza", help="Station name")
    parser.add_argument("--delay", type=float, default=1.0, help="Seconds between demo scenarios")
    parser.add_argument("--no-notify", action="store_true", help="Skip console notifications")
    return parser.parse_args()


def main():
    args = parse_args()
    if args.demo or not args.image:
        run_demo(delay=args.delay)
        return

    event = build_event(
        image_path=args.image,
        route_id=args.route,
        count=args.count,
        stop=args.stop,
        simulated=args.count is not None,
    )
    run_pipeline(event, notify=not args.no_notify)


if __name__ == "__main__":
    main()
