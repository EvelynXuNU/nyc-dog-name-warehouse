from pathlib import Path

import pytest


@pytest.mark.skipif(
    not Path("data/processed/current.json").exists(), reason="Requires a verified warehouse export"
)
def test_dashboard_renders_and_all_selectors_work():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("app/streamlit_app.py").run(timeout=30)
    assert not app.exception
    assert len(app.metric) == 4
    assert app.selectbox[0].value == "LUNA"
    app.selectbox[0].select("BELLA").run(timeout=30)
    assert not app.exception
    app.select_slider[0].set_value(500).run(timeout=30)
    assert not app.exception
    app.selectbox[1].select("10001").run(timeout=30)
    assert not app.exception
