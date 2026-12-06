from scripts.server_memory_example import run_example


def test_portal_server_example_uses_persisted_engine(tmp_path):
    report = run_example(tmp_path / "server.sqlite")
    assert report["passed"] == 8
    assert set(report["operations"]) >= {"REPLACE", "MODIFY", "COEXIST", "REJECT", "CONFLICT"}
