# Status

## Implemented
- deterministic single- and multi-berth scheduling
- non-preemptive strict-priority scheduling
- priority aging: effective priority increases one level per six hours waited
- FCFS, strict-priority and aging-priority comparisons
- total, mean, maximum and nearest-rank p95 wait metrics
- mean, p95 and maximum wait by priority class
- 100-instance synthetic benchmark, unit tests and CI

## Executed 100-instance benchmark

Strict priority reduced total wait by a mean 1.725 hours versus FCFS, but increased maximum/p95 wait in 81 of 100 instances (mean p95 delta +2.915 hours). The six-hour aging policy reduced total wait by a mean 1.233 hours, but still increased maximum/p95 wait in 69 of 100 instances (mean p95 delta +1.445 hours). Aging therefore mitigates, but does not eliminate, tail-wait and starvation trade-offs. Class-level p95 and maximum waits are included in the archived per-instance artifact: [CI run 52158641232](https://github.com/Hafiz-IIT/port-operations-simulator/actions/runs/52158641232).

## Evidence boundary
The benchmark uses generated vessel arrivals and service times, not measured port telemetry. Results describe this workload only; no live port deployment or operational fairness guarantee is claimed.
