import subprocess
import sys

from infra_demo.seed import seed


def test_seed_is_repeatable_and_passes_the_same_safety_checks(world):
    with world.sessions.begin() as db:
        first = seed(db)
    with world.sessions.begin() as db:
        assert seed(db) == first | {"new_projects": 0}
    assert len(world.ok("get", "/stories")["stories"]) == 4
    # Bài mẫu cũng phải sạch như bài thật.
    for role in ("marketing", "company"):
        for item in world.ok("get", "/reviews", role=role)["published"]:
            assert item["findings"] == [], item["student_name"]


def test_application_does_not_load_demo_data():
    result = subprocess.run([sys.executable, "-c", """
import sys, app.main
assert not [name for name in sys.modules if name.startswith('infra_demo')]
"""], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
