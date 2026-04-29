import logging
import os

from dash import Dash
from Preprocessing import FlightPreprocessor
import model as mdl
import layout

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

# ── 1. Load & preprocess data ─────────────────────────────────────────────────
logger.info("Loading data …")
df = (
    FlightPreprocessor("Flight Price Prediction.csv")
    .load()
    .drop_columns()
    .fix_duration()
    .get_dataframe()
)
logger.info("Rows loaded: %d", len(df))

# ── 2. Load or train model ────────────────────────────────────────────────────
if not os.path.exists("model.pkl"):
    logger.info("model.pkl not found — training now (this may take a minute) …")
    bundle = mdl.train(df)
    logger.info("Training complete.")
else:
    logger.info("Loading model …")
    bundle = mdl.load()

logger.info("R² = %s", bundle["metrics"]["r2"])

# ── 3. Create Dash app ────────────────────────────────────────────────────────
app = Dash(
    __name__,
    title="Flight Price Dashboard",
    suppress_callback_exceptions=True,
)
server = app.server   # exposed for Gunicorn / Plotly Cloud deployment

# ── 4. Build layout ───────────────────────────────────────────────────────────
app.layout = layout.build_layout(df, bundle)

# ── 5. Register callbacks ─────────────────────────────────────────────────────
layout.register_callbacks(app, df, bundle)

# ── 6. Run ────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    logger.info("Dashboard running at  http://127.0.0.1:8050")
    app.run(debug=True)