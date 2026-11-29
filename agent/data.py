"""Loads the seven CSVs once; keeps source row IDs for traceability."""
from pathlib import Path
from typing import Any
import pandas as pd

FILES = {
    "sku": "sku_master.csv",
    "batch": "batch_master.csv",
    "stockist": "stockist_master.csv",
    "sales": "primary_sales.csv",
    "stock": "cnf_stock_snapshot.csv",
    "claims": "expiry_claims.csv",
    "emails": "claim_emails.csv",
}

def _norm_code(value: Any) -> str:
    if pd.isna(value): return ""
    return str(value).strip().upper()

def _number(value: Any):
    if pd.isna(value) or str(value).strip() == "": return None
    try: return float(str(value).replace(",", "").replace("₹", "").strip())
    except (ValueError, TypeError): return None

class DataStore:
    def __init__(self, data_dir: Path):
        self.data_dir = Path(data_dir)
        self.tables: dict[str, pd.DataFrame] = {}
        self.loaded = False

    def source_signature(self) -> tuple[tuple[str, int | None, int | None], ...]:
        signature = []
        for filename in FILES.values():
            try:
                file_stat = (self.data_dir / filename).stat()
            except FileNotFoundError:
                signature.append((filename, None, None))
            else:
                signature.append((filename, file_stat.st_mtime_ns, file_stat.st_size))
        return tuple(signature)

    def load(self):
        for key, filename in FILES.items():
            path = self.data_dir / filename
            if path.exists():
                df = pd.read_csv(path, dtype=str, keep_default_na=True)
                df.insert(0, "_source_row", range(2, len(df) + 2))
                df.insert(0, "_source_file", filename)
                self.tables[key] = df
            else:
                self.tables[key] = pd.DataFrame()
        self._normalize()
        self.loaded = True

    def _normalize(self):
        for key, df in self.tables.items():
            if df.empty: continue
            for col in df.columns:
                if any(token in col.lower() for token in ("sku", "batch", "stockist", "cfa", "claim", "invoice")):
                    df[col + "_norm"] = df[col].map(_norm_code)
        # Parse known date columns without deleting original text.
        for df in self.tables.values():
            if df.empty: continue
            for col in df.columns:
                if "date" in col.lower() or col.lower() in {"expiry", "expiry_date", "mfg_date"}:
                    df[col + "_parsed"] = pd.to_datetime(df[col], errors="coerce", dayfirst=True)

    def dataset_status(self):
        return {k: {"file": FILES[k], "rows": int(len(v)), "present": not v.empty}
                for k, v in self.tables.items()}

    @staticmethod
    def _col(df, candidates):
        lower = {c.lower(): c for c in df.columns}
        for candidate in candidates:
            if candidate.lower() in lower: return lower[candidate.lower()]
        for c in df.columns:
            if any(x in c.lower() for x in candidates): return c
        return None

    def summary(self):
        return {"datasets": self.dataset_status(),
                "claims_rows": len(self.tables["claims"]),
                "stock_rows": len(self.tables["stock"]),
                "sales_rows": len(self.tables["sales"]),
                "scope_note": "Static training extracts; not live ERP/WMS or secondary sell-through."}

    def claim_lookup(self, claim_no: str):
        df = self.tables["claims"]
        col = self._col(df, ["claim_no", "claim_number", "claim id"])
        if df.empty or not col: return None
        found = df[df[col].map(_norm_code) == _norm_code(claim_no)]
        return [self._record(r) for _, r in found.iterrows()] or None

    def inventory_risks(self, limit=100):
        df = self.tables["stock"].copy()
        if df.empty: return []
        qty_col = self._col(df, ["qty", "closing_qty", "stock_qty", "quantity"])
        exp_col = self._col(df, ["expiry_date", "expiry"])
        sku_col = self._col(df, ["sku_code", "sku"])
        batch_col = self._col(df, ["batch_no", "batch"])
        cfa_col = self._col(df, ["cfa_code", "cfa"])
        if not qty_col or not exp_col: return []
        df["_qty_num"] = df[qty_col].map(_number)
        df["_expiry"] = pd.to_datetime(df[exp_col], errors="coerce", dayfirst=True)
        today = pd.Timestamp.now().normalize()
        df["_days_to_expiry"] = (df["_expiry"] - today).dt.days
        df = df[df["_qty_num"].fillna(0) > 0].copy()
        df = df.sort_values("_days_to_expiry", na_position="last")
        result = []
        for _, row in df.head(limit).iterrows():
            days = row["_days_to_expiry"]
            result.append({
                "sku": row.get(sku_col, "") if sku_col else "",
                "batch": row.get(batch_col, "") if batch_col else "",
                "cfa": row.get(cfa_col, "") if cfa_col else "",
                "quantity": row["_qty_num"],
                "days_to_expiry": None if pd.isna(days) else int(days),
                "risk": "unknown_expiry" if pd.isna(days) else ("expiry_block_window" if days < 60 else ("near_expiry" if days <= 90 else "monitor")),
                "evidence": self._source(row),
                "policy_source": "CO-POL-014 §7.2, p.4 (CFA stock <60 days blocked)",
            })
        return result

    @staticmethod
    def _source(row):
        return {"file": row.get("_source_file"), "row": int(row.get("_source_row", 0))}

    @classmethod
    def _record(cls, row):
        out = {k: (None if pd.isna(v) else str(v)) for k, v in row.items() if not k.endswith("_parsed")}
        out["evidence"] = cls._source(row)
        return out
