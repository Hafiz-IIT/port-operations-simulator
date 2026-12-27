# Port Operations Simulator

A discrete-event port scheduling prototype with FCFS, strict-priority and aging-priority policies.

## Implemented
- single- and multi-berth scheduling
- non-preemptive strict priority
- aging policy that raises effective priority one level per six hours waited
- total, mean, maximum and p95 waiting time
- p95 and maximum wait by priority class
- throughput, makespan and berth utilization
- 100-instance reproducible benchmark

## Executed benchmark

Strict priority reduced total wait by a mean 1.725 hours versus FCFS, but increased maximum/p95 wait in 81 of 100 instances (mean p95 delta +2.915 hours). Six-hour aging reduced total wait by a mean 1.233 hours, while increasing maximum/p95 wait in 69 of 100 instances (mean p95 delta +1.445 hours). Aging reduces but does not eliminate tail-wait trade-offs. The artifact includes class-specific wait distributions. [CI run 52158641232](https://github.com/Hafiz-IIT/port-operations-simulator/actions/runs/52158641232).

## Limitations

All arrivals and service times are synthetic. This is not a port digital twin, live terminal integration or operational fairness guarantee.
