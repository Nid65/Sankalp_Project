from pathlib import Path

from streamlit.testing.v1 import AppTest

from agent.data import DataStore

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def test_streamlit_dashboard_renders():
    app = AppTest.from_file(str(APP_PATH)).run(timeout=30)

    assert not app.exception
    assert any(element.value == "Channel Risk Workbench" for element in app.title)


def test_source_signature_changes_when_file_appears(tmp_path):
    store = DataStore(tmp_path)
    missing_signature = store.source_signature()

    (tmp_path / "sku_master.csv").write_text("sku_code\nSKU-1\n", encoding="utf-8")

    assert store.source_signature() != missing_signature
