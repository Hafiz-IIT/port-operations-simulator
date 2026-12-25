# Evaluation

## Question
How do berth capacity and allocation policy affect waiting time and throughput in a controlled port simulation?

## Metrics
- Average wait
- Maximum wait
- Throughput
- Berth utilization
- Queue length

## Falsification
- Two vessels overlap on one berth.
- A vessel starts before arrival.
- More available berth capacity increases wait solely due to scheduler error.


## FCFS versus priority benchmark

`run_priority_benchmark.py` compares first-come-first-served and non-preemptive priority scheduling on 100 deterministic generated single-berth workloads. It reports total-wait and maximum-wait deltas, including cases where priority scheduling worsens waiting time. CI executes the benchmark and archives per-instance schedules and metrics. This is a synthetic scheduling comparison, not a port-operations validation; low-priority starvation and service-time uncertainty remain important extensions.


## Executed 100-instance result

CI run `51772940058` completed 100 synthetic single-berth workloads. Non-preemptive priority scheduling reduced total waiting time relative to FCFS in 56/100 instances and increased it in 44/100. The mean total-wait delta (priority minus FCFS) was -1.72539 hours. However, maximum wait increased in 81/100 instances, with a mean maximum-wait delta of +2.91476 hours. The result illustrates a total-wait versus worst-case-wait trade-off; it does not justify priority scheduling without an explicit fairness or starvation policy.
