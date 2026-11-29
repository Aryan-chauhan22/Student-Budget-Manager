"""Automated tests for validation, CSV storage and analytics."""
import tempfile,unittest
from pathlib import Path
from finance_core import *

class ValidationTests(unittest.TestCase):
    def test_valid_money(self): self.assertEqual(parse_money("250"),250)
    def test_money_commas(self): self.assertEqual(parse_money("1,250.50"),1250.5)
    def test_money_text(self):
        with self.assertRaises(ValidationError): parse_money("abc")
    def test_money_zero(self):
        with self.assertRaises(ValidationError): parse_money("0")
    def test_money_negative(self):
        with self.assertRaises(ValidationError): parse_money("-3")
    def test_budget_zero(self): self.assertEqual(parse_budget("0"),0)
    def test_budget_negative(self):
        with self.assertRaises(ValidationError): parse_budget("-1")
    def test_date_valid(self): self.assertEqual(parse_date("2026-11-28"),"2026-11-28")
    def test_date_invalid(self):
        with self.assertRaises(ValidationError): parse_date("28/11/2026")
    def test_date_empty(self):
        with self.assertRaises(ValidationError): parse_date("")

class RepositoryTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.repo=CSVRepository(self.temp.name)
    def tearDown(self): self.temp.cleanup()
    def item(self,identifier="A1"): return Transaction(identifier,"2026-11-28","Income","Stipend",5000)
    def test_files_created(self):
        self.assertTrue(Path(self.temp.name,"transactions.csv").exists())
        self.assertTrue(Path(self.temp.name,"budget.csv").exists())
    def test_add_and_read(self):
        self.repo.add(self.item()); self.assertEqual(len(self.repo.all_transactions()),1)
    def test_duplicate_rejected(self):
        self.repo.add(self.item())
        with self.assertRaises(ValidationError): self.repo.add(self.item())
    def test_update(self):
        self.repo.add(self.item()); self.repo.update(Transaction("A1","2026-11-28","Income","Stipend",6000))
        self.assertEqual(self.repo.all_transactions()[0].amount,6000)
    def test_delete(self):
        self.repo.add(self.item()); self.repo.delete("A1"); self.assertEqual(self.repo.all_transactions(),[])
    def test_missing_delete(self):
        with self.assertRaises(ValidationError): self.repo.delete("none")
    def test_budget_save(self):
        self.repo.set_budget(Budget("Food",2500)); self.assertEqual(self.repo.load_budgets()["Food"],2500)
    def test_export(self):
        self.repo.add(self.item()); path=Path(self.temp.name)/"export.csv"
        self.repo.export(path,self.repo.all_transactions()); self.assertTrue(path.exists())
    def test_backup(self):
        path=Path(self.temp.name)/"backup"; self.repo.backup(path)
        self.assertTrue((path/"budget.csv").exists())

class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.rows=[Transaction("1","2026-11-01","Income","Stipend",10000),
        Transaction("2","2026-11-02","Expense","Food",2000),
        Transaction("3","2026-11-03","Expense","Travel",1000),
        Transaction("4","2026-10-04","Expense","Food",500)]
    def test_totals(self): self.assertEqual(FinanceAnalyzer(self.rows).totals()["balance"],6500)
    def test_expenses(self): self.assertEqual(FinanceAnalyzer(self.rows).by_category()["Food"],2500)
    def test_highest(self): self.assertEqual(FinanceAnalyzer(self.rows).highest_category(),"Food")
    def test_month_summary(self): self.assertEqual(FinanceAnalyzer(self.rows).monthly_summary("2026-11")["expense"],3000)
    def test_month_trend(self): self.assertIn("2026-10",FinanceAnalyzer(self.rows).monthly_trend())
    def test_filter_type(self): self.assertEqual(len(FinanceAnalyzer(self.rows).filter(kind="Income")),1)
    def test_filter_category(self): self.assertEqual(len(FinanceAnalyzer(self.rows).filter(category="Food")),2)
    def test_filter_query(self): self.assertEqual(len(FinanceAnalyzer(self.rows).filter(query="stipend")),1)
    def test_budget_alert(self): self.assertEqual(FinanceAnalyzer(self.rows,{"Food":2000}).budget_status()[0]["status"],"Exceeded")
    def test_insights(self): self.assertTrue(FinanceAnalyzer(self.rows).insights())


class SQLiteRepositoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.repo = SQLiteRepository(self.temp.name)
    def tearDown(self):
        self.temp.cleanup()
    def item(self, identifier="SQL1"):
        return Transaction(identifier, "2026-11-28", "Income", "Stipend", 5000)
    def test_database_created(self):
        self.assertTrue(Path(self.temp.name, "student_budget.db").exists())
    def test_add_and_read(self):
        self.repo.add(self.item())
        self.assertEqual(self.repo.all_transactions()[0].amount, 5000)
    def test_duplicate_rejected(self):
        self.repo.add(self.item())
        with self.assertRaises(ValidationError):
            self.repo.add(self.item())
    def test_update(self):
        self.repo.add(self.item())
        self.repo.update(Transaction("SQL1", "2026-11-28", "Income", "Stipend", 6000))
        self.assertEqual(self.repo.all_transactions()[0].amount, 6000)
    def test_delete(self):
        self.repo.add(self.item())
        self.repo.delete("SQL1")
        self.assertEqual(self.repo.all_transactions(), [])
    def test_budget(self):
        self.repo.set_budget(Budget("Food", 1800))
        self.assertEqual(self.repo.load_budgets()["Food"], 1800)
    def test_csv_migration(self):
        folder = Path(self.temp.name) / "legacy"
        folder.mkdir()
        legacy = CSVRepository(folder)
        legacy.add(Transaction("OLD1", "2026-11-28", "Income", "Stipend", 10000))
        legacy.set_budget(Budget("Food", 1800))
        db = SQLiteRepository(folder)
        self.assertEqual(len(db.all_transactions()), 1)
        self.assertEqual(db.load_budgets()["Food"], 1800)
    def test_deleted_data_does_not_reimport(self):
        folder = Path(self.temp.name) / "legacy_delete"
        folder.mkdir()
        legacy = CSVRepository(folder)
        legacy.add(Transaction("OLD2", "2026-11-28", "Income", "Stipend", 10000))
        db = SQLiteRepository(folder)
        db.delete("OLD2")
        reopened = SQLiteRepository(folder)
        self.assertEqual(reopened.all_transactions(), [])
    def test_backup_and_export(self):
        self.repo.add(self.item())
        out = Path(self.temp.name) / "export.csv"
        self.repo.export(out, self.repo.all_transactions())
        self.assertTrue(out.exists())
        backup = Path(self.temp.name) / "backup"
        files = self.repo.backup(backup)
        self.assertTrue(any(Path(x).name == "student_budget.db" for x in files))


if __name__=="__main__": unittest.main()
