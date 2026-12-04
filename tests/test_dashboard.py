from pathlib import Path

from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parents[1]


def test_dashboard_renders_all_tabs_and_primary_controls():
    app = AppTest.from_file(str(ROOT / "dashboard" / "app.py"), default_timeout=30).run()

    assert len(app.exception) == 0
    assert [tab.label for tab in app.tabs] == [
        "Overview",
        "Historical & sources",
        "Integrated 3-Statement",
        "Valuation & M&A",
        "Hypothetical LBO",
        "Risk & sensitivity",
        "Exports",
    ]
    assert len(app.get("plotly_chart")) >= 3
    assert len(app.get("slider")) >= 7
    assert {button.label for button in app.button} >= {
        "Run Monte Carlo",
        "Create CSV and Excel exports",
    }
