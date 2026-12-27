import unittest

from run_priority_benchmark import run_benchmark


class PriorityBenchmarkTests(unittest.TestCase):
    def test_benchmark_reports_wait_tradeoffs(self):
        result = run_benchmark(seeds=range(4), vessel_count=5)
        self.assertEqual(result["summary"]["instances"], 4)
        self.assertEqual(len(result["per_instance"]), 4)
        self.assertIn("mean_total_wait_delta_priority_minus_fcfs", result["summary"])
        self.assertIn("priority_increases_max_wait_instances", result["summary"])
        self.assertIn("mean_p95_wait_delta_aging_minus_fcfs", result["summary"])
        self.assertIn("wait_by_priority_class", result)
        self.assertIn("aging_priority", result["per_instance"][0])

    def test_benchmark_is_deterministic(self):
        self.assertEqual(run_benchmark(seeds=range(3), vessel_count=4),
                         run_benchmark(seeds=range(3), vessel_count=4))

    def test_invalid_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            run_benchmark(seeds=[1], vessel_count=4)
        with self.assertRaises(ValueError):
            run_benchmark(seeds=[1, 2], vessel_count=1)


if __name__ == "__main__":
    unittest.main()
