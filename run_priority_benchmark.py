"""Compare single-berth FCFS and non-preemptive priority scheduling."""
from __future__ import annotations

import json
import random
from pathlib import Path
from statistics import mean

from port_operations_simulator import Vessel, schedule, summary
from priority_scheduler import PriorityVessel, schedule_single_berth_priority, schedule_metrics


def run_benchmark(seeds=range(100), vessel_count=10):
    seed_list = list(seeds)
    if len(seed_list) < 2 or len(set(seed_list)) != len(seed_list):
        raise ValueError("at least two unique seeds are required")
    if isinstance(vessel_count, bool) or not isinstance(vessel_count, int) or vessel_count < 2:
        raise ValueError("vessel_count must be an integer >= 2")
    rows = []
    for seed in seed_list:
        rng = random.Random(seed)
        vessels = [
            PriorityVessel(
                f"V{i}", round(rng.uniform(0, 12), 3),
                round(rng.uniform(1, 5), 3), rng.randint(0, 3),
            )
            for i in range(vessel_count)
        ]
        fcfs = schedule(
            [Vessel(v.name, v.arrival_hour, v.service_hours) for v in vessels],
            berths=1,
        )
        priority = schedule_single_berth_priority(vessels)
        fcfs_metrics = schedule_metrics(fcfs, berth_count=1)
        priority_metrics = schedule_metrics(priority, berth_count=1)
        rows.append({
            "seed": seed,
            "fcfs": fcfs_metrics,
            "priority": priority_metrics,
            "total_wait_delta_priority_minus_fcfs": (
                priority_metrics["total_wait_hours"] - fcfs_metrics["total_wait_hours"]
            ),
            "max_wait_delta_priority_minus_fcfs": (
                priority_metrics["max_wait_hours"] - fcfs_metrics["max_wait_hours"]
            ),
            "priority_order": [item.vessel for item in priority],
            "fcfs_order": [item.vessel for item in fcfs],
        })
    wait_deltas = [row["total_wait_delta_priority_minus_fcfs"] for row in rows]
    max_deltas = [row["max_wait_delta_priority_minus_fcfs"] for row in rows]
    return {
        "protocol": {
            "seeds": seed_list, "vessel_count": vessel_count,
            "arrival_range_hours": [0, 12], "service_range_hours": [1, 5],
            "priority_values": [0, 1, 2, 3],
            "baseline": "first-come-first-served single berth",
            "treatment": "non-preemptive highest-priority-first among arrived vessels",
        },
        "summary": {
            "instances": len(rows),
            "mean_total_wait_delta_priority_minus_fcfs": mean(wait_deltas),
            "priority_reduces_total_wait_instances": sum(delta < 0 for delta in wait_deltas),
            "priority_increases_total_wait_instances": sum(delta > 0 for delta in wait_deltas),
            "mean_max_wait_delta_priority_minus_fcfs": mean(max_deltas),
            "priority_increases_max_wait_instances": sum(delta > 0 for delta in max_deltas),
        },
        "per_instance": rows,
        "limitations": [
            "synthetic single-berth scheduling only",
            "no service-time uncertainty, berth compatibility, tides, weather or setup times",
            "priority is non-preemptive and can disadvantage low-priority vessels",
            "results describe this generated workload, not real port operations",
        ],
    }


if __name__ == "__main__":
    result = run_benchmark()
    output = Path("results/fcfs_vs_priority_100_instances.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], indent=2, sort_keys=True))
