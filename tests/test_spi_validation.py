"""Essential statistical-diagnostic checks with isolated fictitious data."""

import numpy as np
import pytest
from scipy.stats import gamma, norm

from aquamind.features.spi_validation import holm_adjust, extreme_diagnostic, fit_diagnostic


def test_holm_adjustment_accounts_for_all_tests_and_preserves_order():
    np.testing.assert_allclose(holm_adjust(np.array([.2, .01, .04])), [.2, .03, .08])
    np.testing.assert_allclose(holm_adjust(np.array([.01, .01])), [.02, .02])


def test_stable_tail_and_sensitivity_keep_reference_unchanged():
    # SCÉNARIO FICTIF: arithmetic fixture, never exported as climate observations.
    reference = np.array([1., 2., 3., 4., 5., 8.])
    before = reference.copy()
    value = 30.0
    score = norm.ppf(gamma.cdf(value, 1, scale=2))
    result = extreme_diagnostic(value, score, reference,
                                {"shape": 1., "scale": 2., "zero_probability": 0.})
    np.testing.assert_array_equal(reference, before)
    assert result["stable_tail_spi"] == pytest.approx(norm.isf(np.exp(-15)), abs=1e-12)
    assert result["numerical_difference"] < 1e-9
    assert result["reference_values_at_or_above"] == 0
    assert result["leave_one_out_spi_min"] <= result["leave_one_out_spi_max"]


def test_parametric_bootstrap_diagnostic_uses_fitted_shape_scale_with_fixed_location():
    # SCÉNARIO FICTIF STATISTIQUE: small seeded sample to exercise the diagnostic.
    values = np.random.default_rng(7).gamma(2., 3., size=30)
    shape, _, scale = gamma.fit(values, floc=0)
    result = fit_diagnostic(values, {"shape": shape, "scale": scale, "zero_probability": 0., "status": "ok"}, 1, mc_samples=49)
    assert result["n_valid"] == 30
    assert 0 < result["ad_bootstrap_p"] <= 1
    assert np.isfinite(result["ad_statistic"])
    assert result["bootstrap_samples"] == 49
