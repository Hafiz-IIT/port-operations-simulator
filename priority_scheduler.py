from __future__ import annotations

from dataclasses import dataclass
import math

from port_operations_simulator import BerthAssignment


@dataclass(frozen=True)
class PriorityVessel:
    name: str
    arrival_hour: float
    service_hours: float
    priority: int = 0


def schedule_single_berth_priority(vessels: list[PriorityVessel]) -> list[BerthAssignment]:
    """Non-preemptive single-berth priority scheduling.

    Higher numeric priority wins among vessels that have already arrived.
    If no vessel is waiting, time advances to the next arrival.
    """
    if not isinstance(vessels, list) or any(not isinstance(vessel, PriorityVessel) for vessel in vessels):
        raise ValueError("vessels must be a list of PriorityVessel values")
    pending = list(vessels)
    for vessel in pending:
        if not isinstance(vessel.name, str) or not vessel.name.strip():
            raise ValueError("vessel name must be non-empty")
        if (isinstance(vessel.arrival_hour, bool) or not isinstance(vessel.arrival_hour, (int, float))
                or not math.isfinite(vessel.arrival_hour)):
            raise ValueError("arrival_hour must be finite")
        if (isinstance(vessel.service_hours, bool) or not isinstance(vessel.service_hours, (int, float))
                or not math.isfinite(vessel.service_hours) or vessel.service_hours <= 0):
            raise ValueError("service_hours must be finite and positive")
        if isinstance(vessel.priority, bool) or not isinstance(vessel.priority, int):
            raise ValueError("priority must be an integer")
    names = [v.name for v in pending]
    if len(names) != len(set(names)):
        raise ValueError("vessel names must be unique")
    current = 0.0
    assignments: list[BerthAssignment] = []

    while pending:
        arrived = [v for v in pending if v.arrival_hour <= current]
        if not arrived:
            current = min(v.arrival_hour for v in pending)
            arrived = [v for v in pending if v.arrival_hour <= current]

        vessel = min(
            arrived,
            key=lambda v: (-v.priority, v.arrival_hour, v.name),
        )
        start = max(current, vessel.arrival_hour)
        finish = start + vessel.service_hours
        if not math.isfinite(finish):
            raise OverflowError("berth finish time is not finite")
        if finish <= start:
            raise OverflowError("service interval is below floating-point time resolution")
        assignments.append(
            BerthAssignment(
                vessel=vessel.name,
                berth=0,
                start_hour=start,
                finish_hour=finish,
                wait_hours=start - vessel.arrival_hour,
            )
        )
        current = finish
        pending.remove(vessel)

    return assignments


def schedule_single_berth_aging_priority(
    vessels: list[PriorityVessel], *, aging_interval_hours: float = 6.0
) -> list[BerthAssignment]:
    """Non-preemptive priority scheduling with one effective-priority point per aging interval."""
    if (isinstance(aging_interval_hours, bool) or not isinstance(aging_interval_hours, (int, float))
            or not math.isfinite(aging_interval_hours) or aging_interval_hours <= 0):
        raise ValueError("aging_interval_hours must be finite and positive")
    if not isinstance(vessels, list) or any(not isinstance(vessel, PriorityVessel) for vessel in vessels):
        raise ValueError("vessels must be a list of PriorityVessel values")
    pending = list(vessels)
    for vessel in pending:
        if not isinstance(vessel.name, str) or not vessel.name.strip():
            raise ValueError("vessel name must be non-empty")
        if (isinstance(vessel.arrival_hour, bool) or not isinstance(vessel.arrival_hour, (int, float))
                or not math.isfinite(vessel.arrival_hour)):
            raise ValueError("arrival_hour must be finite")
        if (isinstance(vessel.service_hours, bool) or not isinstance(vessel.service_hours, (int, float))
                or not math.isfinite(vessel.service_hours) or vessel.service_hours <= 0):
            raise ValueError("service_hours must be finite and positive")
        if isinstance(vessel.priority, bool) or not isinstance(vessel.priority, int):
            raise ValueError("priority must be an integer")
    names = [v.name for v in pending]
    if len(names) != len(set(names)):
        raise ValueError("vessel names must be unique")
    current = 0.0
    assignments: list[BerthAssignment] = []
    while pending:
        arrived = [v for v in pending if v.arrival_hour <= current]
        if not arrived:
            current = min(v.arrival_hour for v in pending)
            arrived = [v for v in pending if v.arrival_hour <= current]
        def effective_priority(vessel):
            waited = current - vessel.arrival_hour
            if not math.isfinite(waited):
                raise OverflowError("vessel wait duration is not finite")
            return vessel.priority + math.floor(max(0.0, waited) / aging_interval_hours)
        vessel = min(
            arrived,
            key=lambda v: (-effective_priority(v), v.arrival_hour, v.name),
        )
        start = max(current, vessel.arrival_hour)
        finish = start + vessel.service_hours
        if not math.isfinite(finish) or finish <= start:
            raise OverflowError("berth finish time is not representable")
        assignments.append(BerthAssignment(
            vessel=vessel.name, berth=0, start_hour=start,
            finish_hour=finish, wait_hours=start - vessel.arrival_hour,
        ))
        current = finish
        pending.remove(vessel)
    return assignments


def schedule_wait_by_priority(
    assignments: list[BerthAssignment], vessels: list[PriorityVessel]
) -> dict:
    """Return mean, nearest-rank p95 and max wait by declared priority class."""
    if not isinstance(assignments, list) or not isinstance(vessels, list):
        raise ValueError("assignments and vessels must be lists")
    priorities = {v.name: v.priority for v in vessels}
    if len(priorities) != len(vessels) or any(a.vessel not in priorities for a in assignments):
        raise ValueError("assignments must map uniquely to supplied vessels")
    grouped = {}
    for assignment in assignments:
        grouped.setdefault(priorities[assignment.vessel], []).append(assignment.wait_hours)
    result = {}
    for priority, waits in sorted(grouped.items()):
        ordered = sorted(waits)
        p95 = ordered[max(0, math.ceil(0.95 * len(ordered)) - 1)]
        result[str(priority)] = {
            "vessels": len(waits),
            "mean_wait_hours": sum(waits) / len(waits),
            "p95_wait_hours": p95,
            "max_wait_hours": max(waits),
        }
    return result


def schedule_metrics(assignments: list[BerthAssignment], *, berth_count: int) -> dict:
    """Compute transparent operational KPIs for a completed berth schedule."""
    if isinstance(berth_count, bool) or not isinstance(berth_count, int) or berth_count < 1:
        raise ValueError("berth_count must be a positive integer")
    if not isinstance(assignments, list) or any(
        not isinstance(item, BerthAssignment) for item in assignments
    ):
        raise ValueError("assignments must be a list of BerthAssignment values")
    if not assignments:
        return {
            "vessels": 0, "total_wait_hours": 0.0, "average_wait_hours": 0.0,
            "max_wait_hours": 0.0, "p95_wait_hours": 0.0, "makespan_hours": 0.0,
            "service_hours": 0.0, "berth_utilization": 0.0,
        }
    by_berth: dict[int, list[BerthAssignment]] = {}
    names: set[str] = set()
    for item in assignments:
        if isinstance(item.berth, bool) or not isinstance(item.berth, int) or not 0 <= item.berth < berth_count:
            raise ValueError("assignment berth index is outside berth_count")
        if item.vessel in names:
            raise ValueError("each vessel may appear only once")
        names.add(item.vessel)
        values = (item.start_hour, item.finish_hour, item.wait_hours)
        if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in values):
            raise ValueError("assignment times must be finite")
        if item.finish_hour <= item.start_hour or item.wait_hours < 0:
            raise ValueError("assignment intervals and waits must be valid")
        by_berth.setdefault(item.berth, []).append(item)

    for berth_items in by_berth.values():
        ordered = sorted(berth_items, key=lambda item: item.start_hour)
        for previous, current in zip(ordered, ordered[1:]):
            if current.start_hour < previous.finish_hour:
                raise ValueError("overlapping assignments on the same berth")

    start = min(item.start_hour for item in assignments)
    finish = max(item.finish_hour for item in assignments)
    span = finish - start
    service = sum(item.finish_hour - item.start_hour for item in assignments)
    waits = [item.wait_hours for item in assignments]
    utilization = service / (span * berth_count) if span > 0 else 0.0
    return {
        "vessels": len(assignments),
        "total_wait_hours": sum(waits),
        "average_wait_hours": sum(waits) / len(waits),
        "max_wait_hours": max(waits),
        "p95_wait_hours": sorted(waits)[max(0, math.ceil(0.95 * len(waits)) - 1)],
        "makespan_hours": span,
        "service_hours": service,
        "berth_utilization": utilization,
    }
