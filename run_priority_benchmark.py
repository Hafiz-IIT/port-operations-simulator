"""Compare single-berth FCFS and non-preemptive priority scheduling."""
from __future__ import annotations

import json
import random
from pathlib import Path
from statistics import mean

from port_operations_simulator import Vessel, schedule, summary
from priority_scheduler import (PriorityVessel, schedule_single_berth_priority, schedule_single_berth_aging_priority, schedule_metrics, schedule_wait_by_priority)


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
        aging = schedule_single_berth_aging_priority(vessels, aging_interval_hours=6.0)
        fcfs_metrics = schedule_metrics(fcfs, berth_count=1)
        priority_metrics = schedule_metrics(priority, berth_count=1)
        aging_metrics = schedule_metrics(aging, berth_count=1)
        rows.append({
            "seed": seed,
            "fcfs": fcfs_metrics,
            "priority": priority_metrics,
            "aging_priority": aging_metrics,
            "total_wait_delta_priority_minus_fcfs": (
                priority_metrics["total_wait_hours"] - fcfs_metrics["total_wait_hours"]
            ),
            "total_wait_delta_aging_minus_fcfs": (
                aging_metrics["total_wait_hours"] - fcfs_metrics["total_wait_hours"]
            ),
            "max_wait_delta_priority_minus_fcfs": (
                priority_metrics["max_wait_hours"] - fcfs_metrics["max_wait_hours"]
            ),
            "max_wait_delta_aging_minus_fcfs": (
                aging_metrics["max_wait_hours"] - fcfs_metrics["max_wait_hours"]
            ),
            "p95_wait_delta_priority_minus_fcfs": (
                priority_metrics["p95_wait_hours"] - fcfs_metrics["p95_wait_hours"]
            ),
            "p95_wait_delta_aging_minus_fcfs": (
                aging_metrics["p95_wait_hours"] - fcfs_metrics["p95_wait_hours"]
            ),
            "fcfs_wait_by_priority": schedule_wait_by_priority(fcfs, vessels),
            "priority_wait_by_priority": schedule_wait_by_priority(priority, vessels),
            "aging_wait_by_priority": schedule_wait_by_priority(aging, vessels),
            "priority_order": [item.vessel for item in priority],
            "aging_priority_order": [item.vessel for item in aging],
            "fcfs_order": [item.vessel for item in fcfs],
        })
    wait_deltas = [row["total_wait_delta_priority_minus_fcfs"] for row in rows]
    max_deltas = [row["max_wait_delta_priority_minus_fcfs"] for row in rows]
    aging_wait_deltas = [row["total_wait_delta_aging_minus_fcfs"] for row in rows]
    aging_max_deltas = [row["max_wait_delta_aging_minus_fcfs"] for row in rows]
    p95_deltas = [row["p95_wait_delta_priority_minus_fcfs"] for row in rows]
    aging_p95_deltas = [row["p95_wait_delta_aging_minus_fcfs"] for row in rows]
    priority_classes = sorted({p for row in rows for p in row["fcfs_wait_by_priority"]})
    by_priority = {}
    for priority_class in priority_classes:
        by_priority[priority_class] = {}
        for policy, field in (
            ("fcfs", "fcfs_wait_by_priority"),
            ("strict_priority", "priority_wait_by_priority"),
            ("aging_priority", "aging_wait_by_priority"),
        ):
            class_rows = [row[field][priority_class] for row in rows if priority_class in row[field]]
            by_priority[priority_class][policy] = {
                "instances_with_class": len(class_rows),
                "mean_wait_hours": mean(x["mean_wait_hours"] for x in class_rows),
                "mean_p95_wait_hours": mean(x["p95_wait_hours"] for x in class_rows),
                "mean_max_wait_hours": mean(x["max_wait_hours"] for x in class_rows),
            }
    return {
        "protocol": {
            "seeds": seed_list, "vessel_count": vessel_count,
            "arrival_range_hours": [0, 12], "service_range_hours": [1, 5],
            "priority_values": [0, 1, 2, 3],
            "baseline": "first-come-first-served single berth",
            "treatment": "non-preemptive highest-priority-first among arrived vessels",
            "aging_treatment": "effective priority increases by one point per six hours waited",
        },
        "summary": {
            "instances": len(rows),
            "mean_total_wait_delta_priority_minus_fcfs": mean(wait_deltas),
            "priority_reduces_total_wait_instances": sum(delta < 0 for delta in wait_deltas),
            "priority_increases_total_wait_instances": sum(delta > 0 for delta in wait_deltas),
            "mean_max_wait_delta_priority_minus_fcfs": mean(max_deltas),
            "priority_increases_max_wait_instances": sum(delta > 0 for delta in max_deltas),
            "mean_total_wait_delta_aging_minus_fcfs": mean(aging_wait_deltas),
            "aging_reduces_total_wait_instances": sum(delta < 0 for delta in aging_wait_deltas),
            "aging_increases_total_wait_instances": sum(delta > 0 for delta in aging_wait_deltas),
            "mean_max_wait_delta_aging_minus_fcfs": mean(aging_max_deltas),
            "aging_increases_max_wait_instances": sum(delta > 0 for delta in aging_max_deltas),
            "mean_p95_wait_delta_priority_minus_fcfs": mean(p95_deltas),
            "priority_increases_p95_wait_instances": sum(delta > 0 for delta in p95_deltas),
            "mean_p95_wait_delta_aging_minus_fcfs": mean(aging_p95_deltas),
            "aging_increases_p95_wait_instances": sum(delta > 0 for delta in aging_p95_deltas),
        },
        "wait_by_priority_class": by_priority,
        "per_instance": rows,
        "limitations": [
            "synthetic single-berth scheduling only",
            "no service-time uncertainty, berth compatibility, tides, weather or setup times",
            "strict priority is non-preemptive and can disadvantage low-priority vessels",
            "aging mitigates but does not guarantee absence of starvation for all arrival/service distributions",
            "results describe this generated workload, not real port operations",
        ],
    }


if __name__ == "__main__":
    result = run_benchmark()
    output = Path("results/fcfs_priority_aging_100_instances.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], indent=2, sort_keys=True))
