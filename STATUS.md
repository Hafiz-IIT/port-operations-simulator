# Status

## Implemented
- vessel arrival/service model
- configurable berth count
- earliest-available berth assignment
- non-preemptive priority scheduler for vessels already waiting
- start/finish times and per-vessel wait time
- average/max wait, throughput and utilization summaries
- 100-instance synthetic FCFS-versus-priority benchmark
- tests + CI, examples and research documentation

## Executed benchmark
Across 100 synthetic single-berth workloads, priority scheduling reduced total wait in 56 instances and increased it in 44. Mean total-wait delta (priority minus FCFS) was −1.72539 hours. Maximum wait increased in 81/100 instances, with mean delta +2.91476 hours. See [CI run 51772940058](https://github.com/Hafiz-IIT/port-operations-simulator/actions/runs/51772940058).

## Not claimed
- real port digital twin or AIS integration
- optimal berth allocation proof
- terminal/crane constraints
- service-time uncertainty or starvation/fairness guarantees
- production scheduling

## Boundary
Synthetic single-berth scheduling only. The benchmark demonstrates a total-wait versus worst-case-wait trade-off, not operational port performance or a deployment recommendation.
