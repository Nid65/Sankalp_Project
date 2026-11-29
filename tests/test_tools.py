from pathlib import Path
from agent.data import DataStore

def test_missing_data_is_reported_not_guessed(tmp_path):
    store = DataStore(tmp_path)
    store.load()
    assert store.loaded
    assert store.summary()["claims_rows"] == 0
    assert store.inventory_risks() == []
