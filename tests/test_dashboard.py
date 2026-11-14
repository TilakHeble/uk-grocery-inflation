import pytest

from ukgrocery.config import RESULTS, ROOT

pytest.importorskip("streamlit")
pytestmark = pytest.mark.skipif(not (RESULTS / "forecast.csv").exists(), reason="results absent")


def test_dashboard_runs_and_scenarios_respond():
    from streamlit.testing.v1 import AppTest

    from ukgrocery.scenarios import PRESETS

    at = AppTest.from_file(str(ROOT / "app" / "streamlit_app.py"), default_timeout=300).run()
    assert not at.exception
    base = next(m.value for m in at.metric if m.label == "With your scenario")
    at.selectbox[0].set_value("oils_fats").run()
    assert not at.exception
    at.selectbox[1].set_value(list(PRESETS)[-1]).run()
    assert not at.exception
    assert next(m.value for m in at.metric if m.label == "With your scenario") != base
