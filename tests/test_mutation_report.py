from crashlsm.explore.mutation import run_mutation_report


def test_mutation_report_tiny_has_stable_structure() -> None:
    results = run_mutation_report(tiny=True)
    assert {result.bug for result in results} >= {
        "M1",
        "M2",
        "M3",
        "M4",
        "M5",
        "M6",
        "M7",
        "M8",
        "N1",
        "N2",
    }
    assert all(result.description for result in results)
