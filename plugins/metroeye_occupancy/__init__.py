"""
MetroEye Occupancy plugin for FiftyOne.

Operator:
- analyze_occupancy: writes MetroEye operational fields to the current view.
"""

import fiftyone.operators as foo
import fiftyone.operators.types as types


ROUTES = {
    "P10": {"name": "Palenque - Centro", "capacity": 40, "alternative": "RD15"},
    "RD15": {"name": "Real de Minas - Cabecera", "capacity": 45, "alternative": "P10"},
    "M30": {"name": "Morrorico - Lagos", "capacity": 38, "alternative": "T5"},
    "T5": {"name": "Terminal - UIS", "capacity": 50, "alternative": "M30"},
}


class AnalyzeOccupancy(foo.Operator):
    @property
    def config(self):
        return foo.OperatorConfig(
            name="analyze_occupancy",
            label="MetroEye: Analyze Occupancy",
            description="Compute station occupancy status and suggested operational action.",
            dynamic=False,
            allow_immediate_execution=True,
            allow_delegated_execution=False,
        )

    def resolve_input(self, ctx):
        inputs = types.Object()
        inputs.view_target(ctx)
        inputs.str(
            "count_field",
            label="Person count field",
            description="Numeric sample field containing the detected passenger count.",
            default="person_count",
            required=True,
        )
        inputs.enum(
            "route_id",
            values=list(ROUTES.keys()),
            label="Route",
            default="P10",
            required=True,
        )
        inputs.str(
            "stop",
            label="Station",
            default="Estacion Provenza",
            required=True,
        )
        inputs.bool(
            "overwrite_capacity",
            label="Use custom capacity",
            default=False,
        )
        inputs.int(
            "capacity",
            label="Custom capacity",
            description="Only used when custom capacity is enabled.",
            default=40,
            min=1,
        )
        return types.Property(inputs)

    def execute(self, ctx):
        count_field = ctx.params.get("count_field", "person_count")
        route_id = ctx.params.get("route_id", "P10")
        route = ROUTES.get(route_id, ROUTES["P10"])
        capacity = (
            ctx.params.get("capacity") if ctx.params.get("overwrite_capacity") else route["capacity"]
        )
        stop = ctx.params.get("stop", "Estacion Provenza")

        view = ctx.target_view()
        processed = 0
        status_counts = {"normal": 0, "warning": 0, "critical": 0}

        for sample in view:
            try:
                raw_count = sample.get_field(count_field)
            except Exception:
                raw_count = None
            count = int(raw_count or 0)
            pct = round((count / capacity) * 100, 1)
            status = _status(count, capacity)
            decision = _decision(pct, route_id, route.get("alternative"))

            sample["metroeye_route_id"] = route_id
            sample["metroeye_route_name"] = route["name"]
            sample["metroeye_stop"] = stop
            sample["metroeye_count"] = count
            sample["metroeye_capacity"] = capacity
            sample["metroeye_occupancy_pct"] = pct
            sample["metroeye_status"] = status
            sample["metroeye_action"] = decision["action"]
            sample["metroeye_urgency"] = decision["urgency"]
            sample["metroeye_reason"] = decision["reason"]
            sample["metroeye_user_message"] = decision["user_message"]
            sample.save()

            status_counts[status] += 1
            processed += 1

        return {
            "status": "complete",
            "processed": processed,
            "normal": status_counts["normal"],
            "warning": status_counts["warning"],
            "critical": status_counts["critical"],
        }

    def resolve_output(self, ctx):
        result = ctx.results or {}
        outputs = types.Object()
        outputs.str(
            "summary",
            label="Summary",
            view=types.MarkdownView(),
            default=(
                f"**Processed:** {result.get('processed', 0)} samples\n\n"
                f"- Normal: {result.get('normal', 0)}\n"
                f"- Warning: {result.get('warning', 0)}\n"
                f"- Critical: {result.get('critical', 0)}"
            ),
        )
        return types.Property(outputs)


def _status(count, capacity):
    ratio = count / capacity
    if ratio >= 1.0:
        return "critical"
    if ratio >= 0.85:
        return "warning"
    return "normal"


def _decision(pct, route_id, alternative):
    if pct >= 120:
        return {
            "action": "add_auxiliary",
            "urgency": "high",
            "reason": "Sobrecupo critico. Se requiere bus auxiliar inmediato.",
            "user_message": f"Ruta {route_id} con alta demanda. Bus auxiliar en camino.",
        }
    if pct >= 100:
        return {
            "action": "reduce_interval",
            "urgency": "high",
            "reason": "Capacidad superada. Adelantar el siguiente despacho.",
            "user_message": f"Alta demanda en ruta {route_id}. El proximo bus llegara antes.",
        }
    if pct >= 85 and alternative:
        return {
            "action": "reroute_users",
            "urgency": "medium",
            "reason": f"Cerca del limite. Ruta {alternative} tiene mejor capacidad.",
            "user_message": f"Considere tomar la ruta {alternative}: menor espera ahora.",
        }
    return {
        "action": "monitor",
        "urgency": "low",
        "reason": "Ocupacion dentro de parametros normales.",
        "user_message": f"Ruta {route_id} opera con normalidad.",
    }


def register(p):
    p.register(AnalyzeOccupancy)
