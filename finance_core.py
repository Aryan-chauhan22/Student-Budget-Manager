"""Core data, validation, CSV storage and financial analysis for Batch 17."""
import csv, shutil
from contextlib import contextmanager
from pathlib import Path
from dataclasses import dataclass
from datetime import datetime

class ValidationError(ValueError):
    """A user input or record does not satisfy project rules."""

@dataclass
class Transaction:
    """Represents one income or expense record."""
    id: str
    date: str
    kind: str
    category: str
    amount: float
    description: str = ""
    def validate(self):
        if not self.id.strip(): raise ValidationError("Transaction ID is required.")
        try: datetime.strptime(self.date,"%Y-%m-%d")
        except ValueError: raise ValidationError("Date must be YYYY-MM-DD.")
        if self.kind not in ("Income","Expense"): raise ValidationError("Choose Income or Expense.")
        if not self.category.strip(): raise ValidationError("Category cannot be empty.")
        if self.amount <= 0: raise ValidationError("Amount must be greater than zero.")
        if len(self.description)>160: raise ValidationError("Description must be at most 160 characters.")
        return self
    def to_dict(self):
        return {"ID":self.id,"Date":self.date,"Type":self.kind,"Category":self.category,
                "Amount":f"{self.amount:.2f}","Description":self.description}
    @classmethod
    def from_dict(cls,row):
        return cls(row.get("ID","") or "LEGACY-"+row.get("Date","")+"-"+row.get("Category",""),
                   row.get("Date",""),row.get("Type",""),row.get("Category",""),
                   float(row.get("Amount",0)),row.get("Description",""))

@dataclass
class Budget:
    """Represents a category spending limit."""
    category: str
    amount: float
    def validate(self):
        if not self.category.strip(): raise ValidationError("Category cannot be empty.")
        if self.amount < 0: raise ValidationError("Budget cannot be negative.")
        return self

class CSVRepository:
    """Persists transaction and budget records using CSV files."""
    TRANSACTION_FIELDS=["ID","Date","Type","Category","Amount","Description"]
    BUDGET_FIELDS=["Category","BudgetAmount"]
    def __init__(self,folder="."):
        self.folder=Path(folder); self.folder.mkdir(parents=True,exist_ok=True)
        self.transactions_path=self.folder/"transactions.csv"
        self.budgets_path=self.folder/"budget.csv"
        self.initialize()
    def initialize(self):
        if not self.transactions_path.exists():
            self.write(self.transactions_path,self.TRANSACTION_FIELDS,[])
        else: self.upgrade_legacy_file()
        if not self.budgets_path.exists(): self.write(self.budgets_path,self.BUDGET_FIELDS,[])
    @staticmethod
    def write(path,fields,rows):
        temp=path.with_suffix(path.suffix+".tmp")
        with temp.open("w",newline="",encoding="utf-8") as handle:
            writer=csv.DictWriter(handle,fieldnames=fields); writer.writeheader(); writer.writerows(rows)
        temp.replace(path)
    def upgrade_legacy_file(self):
        with self.transactions_path.open(newline="",encoding="utf-8-sig") as handle:
            reader=csv.DictReader(handle); fields=reader.fieldnames or []; rows=list(reader)
        if fields==self.TRANSACTION_FIELDS: return
        upgraded=[]
        for index,row in enumerate(rows,1):
            upgraded.append({"ID":row.get("ID") or f"OLD-{index:05d}",
                "Date":row.get("Date",""),"Type":row.get("Type",""),
                "Category":row.get("Category",""),"Amount":row.get("Amount","0"),
                "Description":row.get("Description","")})
        self.write(self.transactions_path,self.TRANSACTION_FIELDS,upgraded)
    def all_transactions(self):
        with self.transactions_path.open(newline="",encoding="utf-8-sig") as handle:
            return [Transaction.from_dict(row) for row in csv.DictReader(handle)]
    def save_transactions(self,items):
        self.write(self.transactions_path,self.TRANSACTION_FIELDS,[x.to_dict() for x in items])
    def add(self,item):
        item.validate(); rows=self.all_transactions()
        if any(x.id==item.id for x in rows): raise ValidationError("Duplicate transaction ID.")
        rows.append(item); self.save_transactions(rows)
    def update(self,item):
        item.validate(); rows=self.all_transactions(); found=False
        for i,old in enumerate(rows):
            if old.id==item.id: rows[i]=item; found=True; break
        if not found: raise ValidationError("Transaction not found.")
        self.save_transactions(rows)
    def delete(self,identifier):
        rows=self.all_transactions(); kept=[x for x in rows if x.id!=identifier]
        if len(kept)==len(rows): raise ValidationError("Transaction not found.")
        self.save_transactions(kept)
    def load_budgets(self):
        result={}
        with self.budgets_path.open(newline="",encoding="utf-8-sig") as handle:
            for row in csv.DictReader(handle):
                try: result[row["Category"]]=float(row["BudgetAmount"])
                except (ValueError,KeyError): continue
        return result
    def save_budgets(self,budgets):
        rows=[{"Category":k,"BudgetAmount":f"{v:.2f}"} for k,v in sorted(budgets.items())]
        self.write(self.budgets_path,self.BUDGET_FIELDS,rows)
    def set_budget(self,budget):
        budget.validate(); data=self.load_budgets()
        data[budget.category.strip().title()]=budget.amount; self.save_budgets(data)
    def backup(self,destination):
        target=Path(destination); target.mkdir(parents=True,exist_ok=True)
        return [shutil.copy2(p,target/p.name) for p in (self.transactions_path,self.budgets_path)]
    def export(self,destination,items):
        self.write(Path(destination),self.TRANSACTION_FIELDS,[x.to_dict() for x in items])


class SQLiteRepository:
    """SQLite-backed storage with one-time import of existing CSV data."""
    TRANSACTION_FIELDS = CSVRepository.TRANSACTION_FIELDS
    def __init__(self, folder="."):
        import sqlite3
        self.sqlite3 = sqlite3
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self.db_path = self.folder / "student_budget.db"
        self.is_new_database = not self.db_path.exists()
        self.transactions_path = self.folder / "transactions.csv"
        self.budgets_path = self.folder / "budget.csv"
        self.initialize()

    def connect(self):
        connection = self.sqlite3.connect(self.db_path)
        connection.row_factory = self.sqlite3.Row
        return connection

    @contextmanager
    def connection(self):
        """Provide a short-lived connection with commit, rollback and close."""
        con = self.connect()
        try:
            yield con
            con.commit()
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

    def initialize(self):
        with self.connection() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS transactions (
                id TEXT PRIMARY KEY, date TEXT NOT NULL, kind TEXT NOT NULL,
                category TEXT NOT NULL, amount REAL NOT NULL CHECK(amount > 0),
                description TEXT DEFAULT '')""")
            con.execute("""CREATE TABLE IF NOT EXISTS budgets (
                category TEXT PRIMARY KEY, amount REAL NOT NULL CHECK(amount >= 0))""")
            # Import legacy CSV data once, only when the database is first created.
            # This prevents deleted records from reappearing on later launches.
            if self.is_new_database:
                legacy_repo = CSVRepository(self.folder)
                legacy = legacy_repo.all_transactions()
                budgets = legacy_repo.load_budgets()
                con.executemany(
                    "INSERT OR IGNORE INTO transactions VALUES (?,?,?,?,?,?)",
                    [(x.id, x.date, x.kind, x.category, x.amount, x.description) for x in legacy])
                con.executemany("INSERT OR REPLACE INTO budgets VALUES (?,?)", list(budgets.items()))

    def all_transactions(self):
        with self.connection() as con:
            rows = con.execute("SELECT * FROM transactions ORDER BY date DESC, id DESC").fetchall()
        return [Transaction(row["id"], row["date"], row["kind"], row["category"],
                            float(row["amount"]), row["description"] or "") for row in rows]

    def add(self, item):
        item.validate()
        try:
            with self.connection() as con:
                con.execute("INSERT INTO transactions VALUES (?,?,?,?,?,?)",
                            (item.id, item.date, item.kind, item.category, item.amount, item.description))
        except self.sqlite3.IntegrityError:
            raise ValidationError("Duplicate transaction ID.")

    def update(self, item):
        item.validate()
        with self.connection() as con:
            cursor = con.execute("""UPDATE transactions SET date=?, kind=?, category=?,
                amount=?, description=? WHERE id=?""",
                (item.date, item.kind, item.category, item.amount, item.description, item.id))
            if cursor.rowcount == 0:
                raise ValidationError("Transaction not found.")

    def delete(self, identifier):
        with self.connection() as con:
            cursor = con.execute("DELETE FROM transactions WHERE id=?", (identifier,))
            if cursor.rowcount == 0:
                raise ValidationError("Transaction not found.")

    def load_budgets(self):
        with self.connection() as con:
            rows = con.execute("SELECT category, amount FROM budgets ORDER BY category").fetchall()
        return {row["category"]: float(row["amount"]) for row in rows}

    def set_budget(self, budget):
        budget.validate()
        with self.connection() as con:
            con.execute("INSERT OR REPLACE INTO budgets VALUES (?,?)",
                        (budget.category.strip().title(), budget.amount))

    def export(self, destination, items):
        CSVRepository.write(Path(destination), self.TRANSACTION_FIELDS,
                            [x.to_dict() for x in items])

    def backup(self, destination):
        import shutil
        target = Path(destination)
        target.mkdir(parents=True, exist_ok=True)
        # Ensure pending transactions are checkpointed before copying the database.
        with self.connection() as con:
            con.execute("PRAGMA wal_checkpoint(FULL)")
        copied = [shutil.copy2(self.db_path, target / self.db_path.name)]
        # Also include the original CSV files when present as a human-readable backup.
        for source in (self.transactions_path, self.budgets_path):
            if source.exists():
                copied.append(shutil.copy2(source, target / source.name))
        return copied


class FinanceAnalyzer:
    """Calculates summaries and interpretable spending insights."""
    def __init__(self,items,budgets=None): self.items=list(items); self.budgets=budgets or {}
    def totals(self):
        income=sum(x.amount for x in self.items if x.kind=="Income")
        expense=sum(x.amount for x in self.items if x.kind=="Expense")
        return {"income":income,"expense":expense,"balance":income-expense}
    def by_category(self):
        result={}
        for x in self.items:
            if x.kind=="Expense": result[x.category]=result.get(x.category,0)+x.amount
        return dict(sorted(result.items(),key=lambda pair:pair[1],reverse=True))
    def highest_category(self):
        data=self.by_category(); return max(data,key=data.get) if data else None
    def monthly_trend(self):
        result={}
        for x in self.items:
            month=x.date[:7]; result.setdefault(month,{"income":0.0,"expense":0.0})
            result[month][x.kind.lower()]+=x.amount
        return dict(sorted(result.items()))
    def monthly_summary(self,month):
        return FinanceAnalyzer([x for x in self.items if x.date.startswith(month)],self.budgets).totals()
    def budget_status(self):
        spent=self.by_category(); result=[]
        for category,limit in sorted(self.budgets.items()):
            amount=spent.get(category,0); percent=amount/limit*100 if limit else (100 if amount else 0)
            status="Exceeded" if amount>limit else "Near limit" if limit and percent>=80 else "Within budget"
            result.append({"category":category,"budget":limit,"spent":amount,
                           "remaining":limit-amount,"percent":percent,"status":status})
        return result
    def filter(self,kind="All",category="All",query=""):
        needle=query.casefold().strip(); result=[]
        for x in self.items:
            if kind!="All" and x.kind!=kind: continue
            if category!="All" and x.category!=category: continue
            text=(x.category+" "+x.description+" "+x.date).casefold()
            if needle and needle not in text: continue
            result.append(x)
        return sorted(result,key=lambda x:(x.date,x.id),reverse=True)
    def insights(self):
        if not self.items: return ["Add transactions to generate insights."]
        totals=self.totals(); result=[]
        result.append("Income is higher than expenses." if totals["balance"]>=0 else "Expenses exceed income.")
        if self.highest_category(): result.append("Highest expense category: "+self.highest_category()+".")
        for item in self.budget_status():
            if item["status"]!="Within budget": result.append(item["category"]+" is "+item["status"].lower()+".")
        return result

def parse_money(value):
    try: amount=round(float(str(value).replace(",","").strip()),2)
    except (ValueError,TypeError): raise ValidationError("Enter a valid numeric amount.")
    if amount<=0: raise ValidationError("Amount must be greater than zero.")
    return amount

def parse_budget(value):
    try: amount=round(float(str(value).replace(",","").strip()),2)
    except (ValueError,TypeError): raise ValidationError("Enter a valid numeric budget.")
    if amount<0: raise ValidationError("Budget cannot be negative.")
    return amount

def parse_date(value):
    try: return datetime.strptime(value.strip(),"%Y-%m-%d").date().isoformat()
    except (ValueError,AttributeError): raise ValidationError("Date must be YYYY-MM-DD.")

def currency(value): return f"₹{value:,.2f}"
