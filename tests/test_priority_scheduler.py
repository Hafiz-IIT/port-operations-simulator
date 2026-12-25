import unittest

from port_operations_simulator import BerthAssignment
from priority_scheduler import PriorityVessel, schedule_single_berth_priority, schedule_metrics


class PrioritySchedulerTests(unittest.TestCase):
    def test_priority_applies_to_waiting_vessels(self):
        vessels = [
            PriorityVessel("A", 0, 4, priority=0),
            PriorityVessel("B", 1, 2, priority=1),
            PriorityVessel("C", 1, 2, priority=5),
        ]
        names = [a.vessel for a in schedule_single_berth_priority(vessels)]
        self.assertEqual(names, ["A", "C", "B"])

    def test_positive_service_duration_below_time_resolution_is_rejected(self):
        with self.assertRaises(OverflowError):
            schedule_single_berth_priority([PriorityVessel("A", 1e16, 1.0)])

    def test_does_not_start_before_arrival(self):
        assignment = schedule_single_berth_priority(
            [PriorityVessel("A", 10, 2, priority=1)]
        )[0]
        self.assertEqual(assignment.start_hour, 10)

    def test_metrics_report_wait_makespan_and_utilization(self):
        assignments = schedule_single_berth_priority([
            PriorityVessel("A", 0, 2),
            PriorityVessel("B", 1, 2),
        ])
        metrics = schedule_metrics(assignments, berth_count=1)
        self.assertEqual(metrics["total_wait_hours"], 1)
        self.assertEqual(metrics["makespan_hours"], 4)
        self.assertEqual(metrics["service_hours"], 4)
        self.assertEqual(metrics["berth_utilization"], 1)

    def test_metrics_reject_overlapping_same_berth_assignments(self):
        assignments = [
            BerthAssignment("A", 0, 0, 3, 0),
            BerthAssignment("B", 0, 2, 4, 0),
        ]
        with self.assertRaisesRegex(ValueError, "overlapping"):
            schedule_metrics(assignments, berth_count=1)


if __name__ == "__main__":
    unittest.main()
