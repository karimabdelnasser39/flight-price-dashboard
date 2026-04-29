import pandas as pd


def duration_to_float(val) -> float:
    """
    Convert any duration representation to float hours.

    Accepts:
      - "HH:MM"  string  → e.g. "02:35" → 2.583...
      - "H.M"    string  → e.g. "2.5"   → 2 + 50/60  (legacy CSV format)
      - numeric          → returned as-is (already float hours)

    This is the single source of truth for duration conversion used by
    both Preprocessing and model.py.
    """
    val = str(val).strip()

    if ":" in val:
        # "HH:MM" — standard format after fix_duration()
        parts = val.split(":")
        return int(parts[0]) + int(parts[1]) / 60

    if "." in val:
        # Legacy "H.M" format from raw CSV (e.g. "2.5" means 2h 05m NOT 2.5h)
        h, m = val.split(".", 1)
        return int(h) + int(m) / 60

    # Plain integer string or already a number
    try:
        return float(val)
    except ValueError:
        return 0.0


class FlightPreprocessor:

    def __init__(self, path: str):
        self.path = path
        self.df: pd.DataFrame | None = None

    def load(self) -> "FlightPreprocessor":
        self.df = pd.read_csv(self.path)
        return self

    def drop_columns(self) -> "FlightPreprocessor":
        cols_to_drop = ["Unnamed: 0", "flight"]
        cols_to_drop = [c for c in cols_to_drop if c in self.df.columns]
        self.df = self.df.drop(cols_to_drop, axis=1)
        return self

    def fix_duration(self) -> "FlightPreprocessor":
        """
        Normalise the duration column to "HH:MM" string format so the
        DataFrame is human-readable.  Actual float conversion happens in
        duration_to_float() when needed by the model.
        """
        def _to_hhmm(val) -> str:
            val = str(val).strip()
            if ":" in val:
                # Already HH:MM – normalise zero-padding
                h, m = val.split(":")
                return f"{int(h):02d}:{int(m):02d}"
            if "." in val:
                # Legacy H.M format from raw CSV
                h, m = val.split(".", 1)
                return f"{int(h):02d}:{int(m):02d}"
            # Plain float / integer → treat as whole hours
            hours = float(val)
            h = int(hours)
            m = round((hours - h) * 60)
            return f"{h:02d}:{m:02d}"

        self.df["duration"] = self.df["duration"].apply(_to_hhmm)
        return self

    def get_dataframe(self) -> pd.DataFrame:
        return self.df
