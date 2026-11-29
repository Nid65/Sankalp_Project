"""LangChain tool wrappers around typed DataStore lookups."""
from langchain_core.tools import tool
from agent.data import DataStore

def make_tools(store: DataStore):
    @tool
    def lookup_claim(claim_number: str) -> str:
        """Look up an exact claim number in the supplied claims extract."""
        rows = store.claim_lookup(claim_number)
        return str(rows if rows else {"status": "not_found", "claim_number": claim_number})

    @tool
    def list_inventory_risks(limit: int = 25) -> str:
        """List stock rows ordered by days to expiry, with source row evidence."""
        return str(store.inventory_risks(limit=max(1, min(limit, 100))))

    @tool
    def get_data_summary() -> str:
        """Return which CSV extracts are present and their row counts."""
        return str(store.summary())

    return [lookup_claim, list_inventory_risks, get_data_summary]
