from crashlsm.explore.minimize import minimize_workload
from crashlsm.explore.workload import generate


def test_minimize_workload_never_grows() -> None:
    workload = generate(3, 20)
    minimized = minimize_workload(workload, lambda candidate: len(candidate) < len(workload))
    assert len(minimized) <= len(workload)
