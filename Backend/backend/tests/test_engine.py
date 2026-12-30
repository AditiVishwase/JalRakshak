import unittest

from backend.app import engine


class ScenarioEngineTests(unittest.TestCase):
    def test_variant_selection_keeps_readings_separate(self):
        first = engine.build_readings("simulated_leakage", 168, "variant-1")
        third = engine.build_readings("simulated_leakage", 168, "variant-3")
        self.assertTrue(first)
        self.assertTrue(third)
        self.assertTrue(all(row["simulation_variant"] == "variant-1" for row in first))
        self.assertTrue(all(row["simulation_variant"] == "variant-3" for row in third))
        self.assertEqual({row["leak_pipe_id"] for row in first if row["leak_pipe_id"]}, {"P-04"})
        self.assertEqual({row["leak_pipe_id"] for row in third if row["leak_pipe_id"]}, {"P-06"})

    def test_all_leak_variants_localize_their_ground_truth(self):
        for variant, expected_pipe in (
            ("variant-1", "P-04"),
            ("variant-2", "P-04"),
            ("variant-3", "P-06"),
        ):
            with self.subTest(variant=variant):
                ranked = engine.leaks_payload("simulated_leakage", variant)
                truth = {row["leak_pipe_id"] for row in engine.latest_readings("simulated_leakage", variant)}
                self.assertIn(expected_pipe, truth)
                truth_rank = next((rank for rank in ranked if rank["pipe_id"] == expected_pipe), None)
                self.assertIsNotNone(truth_rank)

    def test_all_supported_scenarios_have_complete_network_topology(self):
        for scenario in engine.SCENARIOS:
            with self.subTest(scenario=scenario["id"]):
                result = engine.network_payload(scenario["id"])
                self.assertEqual(len(result["nodes"]), 8)
                self.assertEqual(len(result["pipes"]), 9)
                self.assertEqual({pipe["id"] for pipe in result["pipes"]}, {pipe["id"] for pipe in engine.PIPES})

    def test_simulated_leak_is_ranked_at_known_location(self):
        ranked = engine.leaks_payload("simulated_leakage")
        self.assertGreaterEqual(ranked[0]["score"], 90)
        self.assertEqual(ranked[0]["pipe_id"], "P-04")
        self.assertTrue(all("ground truth" not in reason.lower() for reason in ranked[0]["evidence"]))

    def test_localisation_evaluation_is_separate_from_detection(self):
        expected = {"variant-1": "P-04", "variant-2": "P-04", "variant-3": "P-06"}
        for variant, ground_truth in expected.items():
            result = engine.localisation_evaluation(variant)
            self.assertEqual(result["ground_truth_pipes"], [ground_truth])

    def test_sensor_fault_and_communication_loss_are_not_leak_ground_truth(self):
        fault_reading = next(row for row in engine.latest_readings("sensor_fault") if row["pipe_id"] == "P-03")
        offline_reading = next(row for row in engine.latest_readings("communication_failure") if row["pipe_id"] == "P-05")
        self.assertTrue(fault_reading["sensor_fault"])
        self.assertIsNone(offline_reading["flow_lps"])
        self.assertEqual(offline_reading["sensor_status"], "offline")
        self.assertIsNone(engine.diagnosis_payload("communication_failure")["causes"][0].get("leak_pipe_id"))

    def test_normal_scenario_has_no_suspected_leaks(self):
        self.assertEqual(engine.leaks_payload("normal_supply"), [])
        self.assertEqual(engine.diagnosis_payload("normal_supply")["severity"], "normal")

    def test_leak_scenario_ranks_injected_pipe_first(self):
        ranked = engine.leaks_payload("simulated_leakage")
        self.assertEqual(ranked[0]["pipe_id"], "P-04")
        self.assertGreater(ranked[0]["score"], ranked[1]["score"])

    def test_analytics_filters_and_sensor_history_preserve_missing_values(self):
        filtered = engine.analytics_payload("simulated_leakage", hours=6, zone="South", pipe_id="P-04")
        self.assertEqual(len(filtered["pressure_series"]), 6)
        history = engine.sensor_history_payload("communication_failure", "FS-P-05", hours=6)
        self.assertEqual(len(history["readings"]), 6)
        self.assertTrue(all(row["value"] is None for row in history["readings"]))

    def test_supply_and_tank_summaries_follow_selected_scenario(self):
        phase = engine.supply_phase_payload("tank_filling")
        tank = engine.tank_state_payload("tank_filling")
        self.assertIn(phase["phase"], {"active", "startup", "restoration", "off", "shutdown"})
        self.assertGreaterEqual(phase["confidence"], 0.0)
        self.assertEqual(tank["state"], "filling")

    def test_diagnosis_includes_expected_baseline_and_related_sensor_evidence(self):
        diagnosis = engine.diagnosis_payload("simulated_leakage")
        self.assertEqual(len(diagnosis["evidence"]), 12)
        self.assertIn("expected_pressure_m", diagnosis["evidence"][0])
        self.assertEqual(diagnosis["sensor_evidence"][0]["id"], "FS-P-04")

    def test_pressure_and_flow_communication_status_are_independent(self):
        rows = engine.build_readings("communication_failure", 168, "variant-1")
        flow_offline = [row for row in rows if row.get("flow_sensor_status") == "offline"]
        pressure_offline = [row for row in rows if row.get("pressure_sensor_status") == "offline"]
        self.assertTrue(flow_offline)
        self.assertFalse(pressure_offline)
        self.assertTrue(all(row["pressure_m"] is not None for row in flow_offline))
        self.assertTrue(all(row["flow_lps"] is None for row in flow_offline))
        pressure_rows = engine.build_readings("communication_failure", 168, "variant-2")
        pressure_offline = [row for row in pressure_rows if row.get("pressure_sensor_status") == "offline"]
        flow_offline = [row for row in pressure_rows if row.get("flow_sensor_status") == "offline"]
        self.assertTrue(pressure_offline)
        self.assertFalse(flow_offline)
        self.assertTrue(all(row["pressure_m"] is None for row in pressure_offline))
        self.assertTrue(all(row["flow_lps"] is not None for row in pressure_offline))

    def test_abnormal_flow_variant_one_is_diagnosed_from_measurements(self):
        diagnosis = engine.diagnosis_payload("abnormal_flow", "variant-1")
        self.assertIn("Abnormal flow", diagnosis["detected_condition"])
        self.assertGreater(diagnosis["confidence"], 0.0)
        self.assertNotEqual(diagnosis["severity"], "normal")

    def test_supply_phase_includes_history_and_confidence(self):
        for scenario in ("normal_supply", "abnormal_pressure", "tank_filling"):
            phase = engine.supply_phase_payload(scenario, "variant-1")
            self.assertIn("phase", phase)
            self.assertIn("phase_history", phase)
            self.assertGreaterEqual(phase["confidence"], 0.0)

    def test_performance_evaluation_reports_real_sample_counts(self):
        result = engine.performance_evaluation()
        self.assertEqual(result["sample_count"], 24)
        self.assertIn("top1_accuracy", result)
        self.assertIn("confusion_matrix", result)


if __name__ == "__main__":
    unittest.main()
