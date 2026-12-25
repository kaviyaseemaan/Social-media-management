# Run in VS Code
1. Open the `social_dashboard` folder in VS Code, then open a terminal.
2. `pip install -r requirements.txt`
3. `python generate_data.py`   (sample Excel data)
4. `python analysis.py`        (summary tables in report.xlsx)
5. `streamlit run app.py`      (opens http://localhost:8501)

To use your own Excel: upload it in the sidebar. The data must be on the first sheet.
If your headings differ, edit `RENAME` in analysis.py.
