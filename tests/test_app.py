from pathlib import Path
import json

import pytest


@pytest.mark.skipif(
    not Path("data/processed/current.json").exists(), reason="Requires a verified warehouse export"
)
def test_dashboard_renders_and_all_selectors_work():
    from streamlit.testing.v1 import AppTest

    app = AppTest.from_file("app/streamlit_app.py").run(timeout=30)
    assert not app.exception
    assert len(app.metric) == 3
    assert app.selectbox[0].value == "LUNA"
    # Regression: the reported hover displayed the full 0.340778... value.
    # Check the actual chart payload, including the label used by its template.
    map_trace = json.loads(app.get("plotly_chart")[0].proto.spec)["data"][1]
    zip_index = map_trace["locations"].index("11377")
    assert map_trace["customdata"][zip_index] == ["12", "749", "1.60%", "1.26%", "+0.34"]
    assert "%{customdata[4]}" in map_trace["hovertemplate"]
    assert map_trace["z"][zip_index] == pytest.approx(0.340778044041164)
    app.selectbox[0].select("BELLA").run(timeout=30)
    assert not app.exception
    app.select_slider[0].set_value(500).run(timeout=30)
    assert not app.exception
    app.selectbox[1].select("10001").run(timeout=30)
    assert not app.exception
