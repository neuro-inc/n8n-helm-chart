import pytest
from apolo_apps_n8n.app_types import MainApplicationConfig, ReplicaCount
from pydantic import ValidationError

from apolo_app_types.protocols.common import AutoscalingHPA


def main_config(replica_scaling):
    return MainApplicationConfig.model_validate(
        {"preset": {"name": "cpu-small"}, "replica_scaling": replica_scaling}
    )


def test_autoscaling_with_zero_min_replicas_is_rejected():
    with pytest.raises(ValidationError, match="min_replicas"):
        main_config(
            {"__type__": "AutoscalingHPA", "min_replicas": 0, "max_replicas": 3}
        )


def test_autoscaling_with_min_above_max_is_rejected():
    with pytest.raises(ValidationError, match="Minimum replicas"):
        main_config(
            {"__type__": "AutoscalingHPA", "min_replicas": 5, "max_replicas": 3}
        )


def test_valid_autoscaling_parses_as_hpa():
    config = main_config(
        {"__type__": "AutoscalingHPA", "min_replicas": 1, "max_replicas": 3}
    )

    assert isinstance(config.replica_scaling, AutoscalingHPA)
    assert config.replica_scaling.max_replicas == 3


@pytest.mark.parametrize(
    "payload", [{"replicas": 2}, {"__type__": "ReplicaCount", "replicas": 2}]
)
def test_fixed_replica_count_parses_as_before(payload):
    config = main_config(payload)

    assert isinstance(config.replica_scaling, ReplicaCount)
    assert config.replica_scaling.replicas == 2


def test_untyped_autoscaling_with_zero_min_replicas_is_rejected():
    with pytest.raises(ValidationError, match="min_replicas"):
        main_config({"min_replicas": 0, "max_replicas": 5})


def test_untyped_autoscaling_with_min_above_max_is_rejected():
    with pytest.raises(ValidationError, match="Minimum replicas"):
        main_config({"min_replicas": 5, "max_replicas": 3})


def test_untyped_valid_autoscaling_parses_as_hpa():
    config = main_config({"min_replicas": 1, "max_replicas": 5})

    assert isinstance(config.replica_scaling, AutoscalingHPA)
    assert config.replica_scaling.max_replicas == 5


def test_autoscaling_with_only_zero_min_replicas_is_rejected():
    with pytest.raises(ValidationError, match="min_replicas"):
        main_config({"min_replicas": 0})


def test_autoscaling_with_only_min_replicas_parses_as_hpa():
    config = main_config({"min_replicas": 2})

    assert isinstance(config.replica_scaling, AutoscalingHPA)
    assert config.replica_scaling.min_replicas == 2
