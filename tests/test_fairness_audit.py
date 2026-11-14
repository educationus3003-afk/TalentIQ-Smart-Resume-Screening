import pytest
from ml.fairness_audit import evaluate


def test_group_fairness_metrics_require_ground_truth():
    rows = [
        {'group': 'group-A', 'qualified': 1, 'selected': 1},
        {'group': 'group-A', 'qualified': 0, 'selected': 0},
        {'group': 'group-B', 'qualified': 1, 'selected': 0},
        {'group': 'group-B', 'qualified': 0, 'selected': 0},
    ]
    result = evaluate(rows)
    assert result['demographic_parity_difference'] == 0.5
    assert result['equal_opportunity_difference'] == 1.0
    assert result['warnings']


def test_missing_qualified_group_does_not_invent_equal_opportunity():
    result = evaluate([
        {'group': 'g1', 'qualified': 0, 'selected': 0},
        {'group': 'g2', 'qualified': 1, 'selected': 1},
    ])
    assert result['equal_opportunity_difference'] is None


def test_invalid_or_missing_groups_rejected():
    with pytest.raises(ValueError):
        evaluate([{'group': 'only', 'qualified': 1, 'selected': 1}])
    with pytest.raises(ValueError):
        evaluate([{'group': 'a', 'qualified': 1, 'selected': 1},
                  {'group': 'b', 'qualified': 1, 'selected': 'unknown'}])
