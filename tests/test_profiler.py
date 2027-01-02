"""Tests for workflow profiling."""

from optimizer.pricing import calculate_cost
from optimizer.profiler import (
    ProfileResult,
    StepTiming,
    estimate_total_cost,
    load_workflow,
    measure_step_times,
    profile_workflow,
)


class TestMeasureStepTimes:
    def test_returns_five_steps(self, simple_workflow):
        times = measure_step_times(simple_workflow)
        assert len(times) == 5

    def test_all_positive(self, simple_workflow):
        times = measure_step_times(simple_workflow)
        assert all(t > 0 for t in times)

    def test_denoise_is_longest(self, simple_workflow):
        times = measure_step_times(simple_workflow)
        step_names = ["vae_encode", "text_encode", "denoise", "vae_decode", "safety_check"]
        denoise_idx = step_names.index("denoise")
        assert times[denoise_idx] == max(times)

    def test_larger_resolution_takes_longer(self, simple_workflow, large_workflow):
        t_small = measure_step_times(simple_workflow)
        t_large = measure_step_times(large_workflow)
        assert sum(t_large) > sum(t_small)

    def test_more_steps_take_longer(self, simple_workflow):
        wf = simple_workflow.copy()
        wf["scheduler"] = {"type": "euler_a", "steps": 100}
        t_short = measure_step_times(simple_workflow)
        t_long = measure_step_times(wf)
        assert sum(t_long) > sum(t_short)

    def test_batch_size_scales(self, simple_workflow):
        wf = simple_workflow.copy()
        wf["batch_size"] = 4
        t_single = measure_step_times(simple_workflow)
        t_batch = measure_step_times(wf)
        assert sum(t_batch) > sum(t_single)


class TestProfileWorkflow:
    def test_returns_profile_result(self, simple_workflow):
        result = profile_workflow(simple_workflow, gpu="a100")
        assert isinstance(result, ProfileResult)
        assert result.workflow_name == "test_workflow"
        assert result.gpu == "a100"

    def test_has_step_timings(self, simple_workflow):
        result = profile_workflow(simple_workflow, gpu="a100")
        assert len(result.steps) == 5
        assert all(isinstance(s, StepTiming) for s in result.steps)

    def test_total_seconds_matches_steps(self, simple_workflow):
        result = profile_workflow(simple_workflow, gpu="a100")
        expected = sum(s.elapsed_seconds for s in result.steps)
        assert abs(result.total_seconds - expected) < 0.01

    def test_vram_estimate_is_positive(self, simple_workflow):
        result = profile_workflow(simple_workflow, gpu="a100")
        assert result.vram_limit_gb > 0

    def test_different_gpus_give_different_times(self, simple_workflow):
        r1 = profile_workflow(simple_workflow, gpu="a100")
        r2 = profile_workflow(simple_workflow, gpu="rtx3090")
        # RTX 3090 is slower, so total time should differ
        assert r1.total_seconds != r2.total_seconds

    def test_step_times_property(self, simple_workflow):
        result = profile_workflow(simple_workflow, gpu="a100")
        assert result.step_times == [s.elapsed_seconds for s in result.steps]


class TestEstimateTotalCost:
    def test_positive_cost(self, simple_workflow):
        profile = profile_workflow(simple_workflow, gpu="a100")
        pricing = {"a100": 2.21}
        cost = estimate_total_cost(profile, pricing)
        assert cost > 0

    def test_unknown_gpu_never_silently_looks_free(self):
        import pytest

        profile = ProfileResult(workflow_name="unknown", gpu="unlisted", total_seconds=3600)
        with pytest.raises(ValueError, match="Unknown GPU"):
            estimate_total_cost(profile, {})

    def test_explicit_custom_gpu_tariff_is_supported(self):
        profile = ProfileResult(workflow_name="custom", gpu="new-gpu", total_seconds=1800)
        assert estimate_total_cost(profile, {"newgpu": 2.0}) == 1.0

    def test_invalid_tariff_and_runtime_are_rejected(self):
        import pytest

        profile = ProfileResult(workflow_name="invalid", gpu="a100", total_seconds=3600)
        for tariff in (-0.1, float("nan"), float("inf"), True):
            with pytest.raises(ValueError, match="tariff"):
                estimate_total_cost(profile, {"a100": tariff})
        for seconds in (-1, float("nan"), float("inf")):
            profile.total_seconds = seconds
            with pytest.raises(ValueError, match="Runtime"):
                estimate_total_cost(profile, {"a100": 1.0})

    def test_scales_with_time(self, simple_workflow):
        profile = profile_workflow(simple_workflow, gpu="a100")
        pricing = {"a100": 2.21}
        cost = estimate_total_cost(profile, pricing)
        # Double the time should double the cost
        profile.total_seconds *= 2
        cost2 = estimate_total_cost(profile, pricing)
        assert abs(cost2 - cost * 2) < 0.001


class TestEstimateTotalCostSafeguards:
    def test_custom_zero_price_is_explicitly_allowed(self):
        profile = ProfileResult(workflow_name="w", gpu="A-100", total_seconds=3600)
        assert estimate_total_cost(profile, {"a100": 0.0}) == 0.0

    def test_unknown_gpu_does_not_silently_look_free(self):
        import pytest

        profile = ProfileResult(workflow_name="w", gpu="unlisted", total_seconds=3600)
        with pytest.raises(ValueError, match="Unknown GPU price"):
            estimate_total_cost(profile, {})

    def test_invalid_override_price_is_rejected(self):
        import pytest

        profile = ProfileResult(workflow_name="w", gpu="a100", total_seconds=3600)
        for invalid_price in (-1.0, float("inf"), float("nan"), True, None):
            with pytest.raises(ValueError, match="hourly price"):
                estimate_total_cost(profile, {"a100": invalid_price})

    def test_invalid_profile_time_is_rejected(self):
        import pytest

        for invalid_runtime in (-1.0, float("inf"), float("nan"), True):
            profile = ProfileResult(workflow_name="w", gpu="a100", total_seconds=invalid_runtime)
            with pytest.raises(ValueError, match="runtime"):
                estimate_total_cost(profile, {})

    def test_override_is_used_instead_of_historical_gpu_price(self):
        profile = ProfileResult(workflow_name="w", gpu="a100", total_seconds=1800)
        assert estimate_total_cost(profile, {"a100": 10.0}) == 5.0


    def test_override_normalizes_gpu_names_instead_of_using_stale_price(self):
        profile = ProfileResult(workflow_name="w", gpu="A-100", total_seconds=3600)
        assert estimate_total_cost(profile, {"A-100": 10.0}) == 10.0
        assert estimate_total_cost(profile, {"a 100": 10.0}) == 10.0

    def test_custom_gpu_with_formatted_override_is_billable(self):
        profile = ProfileResult(workflow_name="w", gpu="new-gpu", total_seconds=1800)
        assert estimate_total_cost(profile, {"New GPU": 3.0}) == 1.5

    def test_ambiguous_normalized_overrides_are_rejected(self):
        import pytest

        profile = ProfileResult(workflow_name="w", gpu="A-100", total_seconds=3600)
        with pytest.raises(ValueError, match="Duplicate GPU pricing override"):
            estimate_total_cost(profile, {"A-100": 10.0, "a100": 0.0})

    def test_invalid_override_names_are_rejected(self):
        import pytest

        profile = ProfileResult(workflow_name="w", gpu="a100", total_seconds=3600)
        for invalid_name in ("", None, 0):
            with pytest.raises(ValueError, match="override names"):
                estimate_total_cost(profile, {invalid_name: 10.0})

    def test_formatted_explicit_zero_and_invalid_prices(self):
        import pytest

        profile = ProfileResult(workflow_name="w", gpu="A-100", total_seconds=3600)
        assert estimate_total_cost(profile, {"A-100": 0.0}) == 0.0
        for invalid_price in (-1.0, float("inf"), float("nan"), True, None):
            with pytest.raises(ValueError, match="hourly price"):
                estimate_total_cost(profile, {"A-100": invalid_price})

    def test_missing_gpu_name_and_pricing_mapping_are_rejected(self):
        import pytest

        for invalid_gpu in ("", None):
            profile = ProfileResult(workflow_name="w", gpu=invalid_gpu, total_seconds=3600)
            with pytest.raises(ValueError, match="GPU name"):
                estimate_total_cost(profile, {})
        profile = ProfileResult(workflow_name="w", gpu="a100", total_seconds=3600)
        with pytest.raises(ValueError, match="overrides must be a mapping"):
            estimate_total_cost(profile, None)


class TestCalculateCost:
    def test_one_hour(self):
        cost = calculate_cost("a100", 3600)
        assert abs(cost - 2.21) < 0.01

    def test_half_hour(self):
        cost = calculate_cost("a100", 1800)
        assert abs(cost - 1.105) < 0.01

    def test_various_gpus(self):
        c1 = calculate_cost("a100", 3600)
        c2 = calculate_cost("h100", 3600)
        assert c2 > c1  # H100 costs more

    def test_unknown_gpu_raises(self):
        import pytest
        with pytest.raises(ValueError):
            calculate_cost("nonexistent_gpu", 100)


class TestLoadWorkflow:
    def test_load_workflow(self, tmp_path):
        import json
        wf = {"name": "test", "resolution": [512, 512]}
        p = tmp_path / "wf.json"
        p.write_text(json.dumps(wf))
        loaded = load_workflow(p)
        assert loaded["name"] == "test"

    def test_missing_file_raises(self):
        import pytest
        with pytest.raises(FileNotFoundError):
            load_workflow("nonexistent.json")
