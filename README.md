# Student Budget Manager Pro — Batch 17

A Tkinter desktop application for recording student income and expenses, setting category budgets, and reviewing spending summaries.

## Features
- Dark-themed dashboard with income, expense, balance and transaction totals
- Add, edit, delete, search and filter transactions
- Category budgets with spending status and alerts
- Category-wise expense bars and financial insights
- SQLite database storage (`student_budget.db`)
- One-time import of existing `transactions.csv` and `budget.csv` data
- CSV export and database backup
- Input validation for dates, categories and amounts

## Requirements
- Python 3.9 or newer
- Tkinter (included with most Windows Python installations)
- SQLite (included in Python's standard library)

No third-party Python packages are required.

## Run on Windows
1. Extract the project ZIP.
2. Open the `Student_Budget_Manager_Pro` folder.
3. Double-click `run_windows.bat`, or open Command Prompt in this folder.
4. Run `py main.py`.

If `py` is unavailable, try `python main.py`.

## Run automated tests
Open Command Prompt in the project folder and run:

```bash
py -m unittest -v
```

The project test suite currently contains 38 tests covering validation, CSV compatibility, SQLite storage, CRUD operations, budgets, exports, backups and analytics.

## Data files
- `student_budget.db` — main SQLite database, created automatically
- `transactions.csv` and `budget.csv` — legacy import files retained for compatibility
- CSV export and backup are available from the application

Do not upload a personal database or real financial records to a public repository. The `.gitignore` excludes the live database by default.

## Team
**Batch 17**
- Aryan Chauhan — S26CSEU0597
- Naisha Sharma — S26CSEU0570
- Apoorva — S26CSEU0598
- Naman — S26CSEU0594
- Abhay Singh Tomar — S26CSEU0583

## Academic notes
Update the report with real application screenshots, actual teammate contributions, and the final repository URL before submitting. Do not claim user testing or contributions that were not completed.
