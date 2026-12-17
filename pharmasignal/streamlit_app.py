"""Entry point for Streamlit Community Cloud.

It runs the dashboard in src/app.py. Start the app from the repo root with:
    streamlit run streamlit_app.py
"""

from pathlib import Path
import runpy

runpy.run_path(str(Path(__file__).resolve().parent / "src" / "app.py"), run_name="__main__")
