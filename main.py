"""Tkinter GUI for Student Budget Manager Pro. Run with: python main.py"""
import tkinter as tk
from tkinter import ttk,messagebox,filedialog
from datetime import date
from finance_core import *

NAVY="#111827"; BLUE="#8B5CF6"; GREEN="#34D399"; RED="#FB7185"
BG="#0B1120"; PANEL="#172033"; TEXT="#E5E7EB"; MUTED="#9CA3AF"

class BudgetManagerApp:
    """Main GUI controller: navigation, forms, tables and reports."""
    def __init__(self,root):
        self.root=root; root.title("Student Budget Manager Pro")
        root.geometry("1160x740"); root.minsize(950,620); root.configure(bg=BG)
        self.repo=SQLiteRepository(); self.style()
        self.build_shell(); self.dashboard()
    def style(self):
        s=ttk.Style()
        try: s.theme_use("clam")
        except tk.TclError: pass
        s.configure("Treeview",rowheight=29,font=("Segoe UI",10),background=PANEL,
                    fieldbackground=PANEL,foreground=TEXT)
        s.map("Treeview",background=[("selected","#4C1D95")],foreground=[("selected","white")])
        s.configure("Treeview.Heading",font=("Segoe UI",10,"bold"),background="#26334A",foreground=TEXT)
        s.configure("TEntry",padding=7); s.configure("TCombobox",padding=6)
    def build_shell(self):
        head=tk.Frame(self.root,bg=NAVY,height=74); head.pack(fill="x"); head.pack_propagate(False)
        tk.Label(head,text="₹",font=("Segoe UI",26,"bold"),bg=NAVY,fg="#7DD3A7").pack(side="left",padx=20)
        block=tk.Frame(head,bg=NAVY); block.pack(side="left",pady=12)
        tk.Label(block,text="Student Budget Manager Pro",font=("Segoe UI",17,"bold"),bg=NAVY,fg="white").pack(anchor="w")
        tk.Label(block,text="A finance companion for students",font=("Segoe UI",9),bg=NAVY,fg="#A5B4FC").pack(anchor="w")
        tk.Label(head,text="BATCH 17",bg=NAVY,fg="#B9F2D0",font=("Segoe UI",10,"bold")).pack(side="right",padx=24)
        body=tk.Frame(self.root,bg=BG); body.pack(fill="both",expand=True)
        nav=tk.Frame(body,bg=PANEL,width=205); nav.pack(side="left",fill="y"); nav.pack_propagate(False)
        tk.Label(nav,text="WORKSPACE",bg=PANEL,fg=MUTED,font=("Segoe UI",9,"bold")).pack(anchor="w",padx=18,pady=20)
        for label,method in [("Dashboard",self.dashboard),("Transactions",self.transactions),
            ("Add Transaction",self.add_form),("Budgets",self.budgets),("Reports & Insights",self.reports)]:
            tk.Button(nav,text="  "+label,command=method,anchor="w",relief="flat",bg=PANEL,
                fg=TEXT,font=("Segoe UI",10),padx=14,pady=12).pack(fill="x",padx=8,pady=2)
        tk.Frame(nav,bg="#334155",height=1).pack(fill="x",padx=15,pady=12)
        tk.Button(nav,text="  Backup Data",command=self.backup,anchor="w",relief="flat",bg=PANEL,
            fg=TEXT,padx=14,pady=10).pack(fill="x",padx=8)
        tk.Button(nav,text="  Export CSV",command=self.export,anchor="w",relief="flat",bg=PANEL,
            fg=TEXT,padx=14,pady=10).pack(fill="x",padx=8)
        self.content=tk.Frame(body,bg=BG); self.content.pack(side="left",fill="both",expand=True,padx=22,pady=20)
        foot=tk.Frame(self.root,bg="#111827",height=26); foot.pack(fill="x"); foot.pack_propagate(False)
        tk.Label(foot,text="Batch 17 • Computational Thinking and Programming",bg="#111827",fg=MUTED).pack(side="left",padx=16)
        tk.Label(foot,text="Local CSV storage",bg="#111827",fg=MUTED).pack(side="right",padx=16)
    def clear(self):
        for widget in self.content.winfo_children(): widget.destroy()
    def heading(self,title,subtitle=""):
        tk.Label(self.content,text=title,bg=BG,fg=TEXT,font=("Segoe UI",21,"bold")).pack(anchor="w")
        if subtitle: tk.Label(self.content,text=subtitle,bg=BG,fg=MUTED).pack(anchor="w",pady=(3,15))
    def data(self): return self.repo.all_transactions(),self.repo.load_budgets()
    def analyzer(self):
        items,budgets=self.data(); return FinanceAnalyzer(items,budgets)
    def card(self,parent,label,value,color):
        box=tk.Frame(parent,bg=PANEL,padx=15,pady=14,highlightbackground="#334155",highlightthickness=1)
        tk.Label(box,text=label.upper(),bg=PANEL,fg=MUTED,font=("Segoe UI",9,"bold")).pack(anchor="w")
        tk.Label(box,text=value,bg=PANEL,fg=color,font=("Segoe UI",18,"bold")).pack(anchor="w",pady=8)
        return box
    def dashboard(self):
        self.clear(); self.heading("Dashboard","Your financial overview at a glance.")
        a=self.analyzer(); total=a.totals(); items=a.items
        row=tk.Frame(self.content,bg=BG); row.pack(fill="x")
        cards=[("Income",currency(total["income"]),GREEN),("Expenses",currency(total["expense"]),RED),
               ("Balance",currency(total["balance"]),BLUE),("Transactions",str(len(items)),NAVY)]
        for i,values in enumerate(cards):
            self.card(row,*values).grid(row=0,column=i,sticky="nsew",padx=(0,9))
            row.grid_columnconfigure(i,weight=1)
        lower=tk.Frame(self.content,bg=BG); lower.pack(fill="both",expand=True,pady=16)
        left=tk.Frame(lower,bg=PANEL,padx=16,pady=14); left.pack(side="left",fill="both",expand=True,padx=(0,8))
        tk.Label(left,text="Expenses by category",bg=PANEL,fg=TEXT,font=("Segoe UI",12,"bold")).pack(anchor="w")
        self.bars(left,a.by_category())
        right=tk.Frame(lower,bg=PANEL,padx=16,pady=14,width=300); right.pack(side="left",fill="y"); right.pack_propagate(False)
        tk.Label(right,text="Smart insights",bg=PANEL,fg=TEXT,font=("Segoe UI",12,"bold")).pack(anchor="w")
        for text in a.insights(): tk.Label(right,text="• "+text,bg=PANEL,fg=TEXT,wraplength=250,justify="left").pack(anchor="w",pady=7)
        recent=tk.Frame(self.content,bg=PANEL,padx=12,pady=10); recent.pack(fill="x")
        tk.Label(recent,text="Recent transactions",bg=PANEL,fg=TEXT,font=("Segoe UI",11,"bold")).pack(anchor="w")
        self.make_tree(recent,a.filter()[:5],height=5)
    def bars(self,parent,values):
        canvas=tk.Canvas(parent,bg=PANEL,height=210,highlightthickness=0); canvas.pack(fill="x",expand=True)
        if not values:
            canvas.create_text(180,95,text="No expense records yet",fill=MUTED); return
        maximum=max(values.values()) or 1
        for i,(category,amount) in enumerate(list(values.items())[:7]):
            y=22+i*27; canvas.create_text(3,y,text=category[:15],anchor="w",fill=TEXT)
            width=290*amount/maximum
            canvas.create_rectangle(110,y-7,110+width,y+7,fill=BLUE,outline="")
            canvas.create_text(410,y,text=currency(amount),anchor="w",fill=MUTED,font=("Segoe UI",8))
    def make_tree(self,parent,items,height=12):
        cols=("date","kind","category","amount","description")
        tree=ttk.Treeview(parent,columns=cols,show="headings",height=height)
        for col,label,width in zip(cols,["Date","Type","Category","Amount","Description"],[100,85,130,110,260]):
            tree.heading(col,text=label); tree.column(col,width=width,anchor="w")
        for item in items:
            tree.insert("","end",iid=item.id,values=(item.date,item.kind,item.category,currency(item.amount),item.description))
        tree.pack(fill="both",expand=True); return tree
    def transactions(self):
        self.clear(); self.heading("Transactions","Search and manage your income and expense records.")
        bar=tk.Frame(self.content,bg=BG); bar.pack(fill="x",pady=(0,10))
        self.kind=tk.StringVar(value="All"); self.category=tk.StringVar(value="All"); self.query=tk.StringVar()
        items,_=self.data(); categories=["All"]+sorted({x.category for x in items})
        ttk.Combobox(bar,textvariable=self.kind,values=["All","Income","Expense"],state="readonly",width=12).pack(side="left",padx=4)
        ttk.Combobox(bar,textvariable=self.category,values=categories,state="readonly",width=16).pack(side="left",padx=4)
        ttk.Entry(bar,textvariable=self.query,width=25).pack(side="left",padx=4)
        tk.Button(bar,text="Apply",command=self.refresh,bg=BLUE,fg="white",relief="flat",padx=14,pady=7).pack(side="left",padx=4)
        tk.Button(bar,text="Clear",command=self.clear_filters,bg="#334155",relief="flat",padx=14,pady=7).pack(side="left")
        panel=tk.Frame(self.content,bg=PANEL,padx=10,pady=10); panel.pack(fill="both",expand=True)
        self.tree=self.make_tree(panel,FinanceAnalyzer(items).filter(),height=14)
        actions=tk.Frame(self.content,bg=BG); actions.pack(fill="x",pady=10)
        tk.Button(actions,text="Add",command=self.add_form,bg=GREEN,fg="white",relief="flat",padx=15,pady=8).pack(side="left")
        tk.Button(actions,text="Edit selected",command=self.edit,bg=BLUE,fg="white",relief="flat",padx=15,pady=8).pack(side="left",padx=7)
        tk.Button(actions,text="Delete selected",command=self.delete,bg="#3B2632",fg=RED,relief="flat",padx=15,pady=8).pack(side="left")
    def refresh(self):
        if not hasattr(self,"tree") or not self.tree.winfo_exists(): return
        for row in self.tree.get_children(): self.tree.delete(row)
        items,_=self.data()
        for x in FinanceAnalyzer(items).filter(self.kind.get(),self.category.get(),self.query.get()):
            self.tree.insert("","end",iid=x.id,values=(x.date,x.kind,x.category,currency(x.amount),x.description))
    def clear_filters(self):
        self.kind.set("All"); self.category.set("All"); self.query.set(""); self.refresh()
    def selected(self):
        selected=self.tree.selection()
        if not selected: messagebox.showwarning("Select record","Select a transaction first."); return None
        return selected[0]
    def edit(self):
        identifier=self.selected()
        if identifier:
            item=next((x for x in self.repo.all_transactions() if x.id==identifier),None)
            if item: self.add_form(item)
    def delete(self):
        identifier=self.selected()
        if identifier and messagebox.askyesno("Confirm","Delete selected transaction?"):
            try: self.repo.delete(identifier); self.transactions()
            except ValidationError as error: messagebox.showerror("Error",str(error))
    def add_form(self,existing=None):
        self.clear(); editing=existing is not None
        self.heading("Edit transaction" if editing else "Add transaction","Enter the details below.")
        panel=tk.Frame(self.content,bg=PANEL,padx=24,pady=22); panel.pack(anchor="nw",fill="x")
        self.v_kind=tk.StringVar(value=existing.kind if editing else "Expense")
        self.v_date=tk.StringVar(value=existing.date if editing else date.today().isoformat())
        self.v_category=tk.StringVar(value=existing.category if editing else "")
        self.v_amount=tk.StringVar(value=str(existing.amount) if editing else "")
        self.v_desc=tk.StringVar(value=existing.description if editing else "")
        fields=[("Type",self.v_kind),("Date YYYY-MM-DD",self.v_date),("Category",self.v_category),
                ("Amount ₹",self.v_amount),("Description",self.v_desc)]
        for i,(label,var) in enumerate(fields):
            tk.Label(panel,text=label,bg=PANEL,fg=TEXT,font=("Segoe UI",10,"bold")).grid(row=i,column=0,sticky="w",padx=(0,25),pady=8)
            if i==0: ttk.Combobox(panel,textvariable=var,values=["Income","Expense"],state="readonly",width=36).grid(row=i,column=1,sticky="w")
            else: ttk.Entry(panel,textvariable=var,width=39).grid(row=i,column=1,sticky="w")
        self.error=tk.StringVar()
        tk.Label(panel,textvariable=self.error,bg=PANEL,fg=RED).grid(row=5,column=1,sticky="w")
        buttons=tk.Frame(panel,bg=PANEL); buttons.grid(row=6,column=1,sticky="w",pady=12)
        tk.Button(buttons,text="Save",command=lambda:self.save(existing),bg=GREEN,fg="white",relief="flat",padx=18,pady=8).pack(side="left")
        tk.Button(buttons,text="Cancel",command=self.transactions,relief="flat",padx=18,pady=8).pack(side="left",padx=8)
    def save(self,existing=None):
        try:
            category=self.v_category.get().strip().title()
            if not category: raise ValidationError("Category cannot be empty.")
            item=Transaction(existing.id if existing else make_id(),parse_date(self.v_date.get()),
                self.v_kind.get(),category,parse_money(self.v_amount.get()),self.v_desc.get().strip())
            if existing: self.repo.update(item)
            else: self.repo.add(item)
            messagebox.showinfo("Saved","Transaction saved successfully."); self.transactions()
        except ValidationError as error: self.error.set(str(error))
        except OSError as error: messagebox.showerror("File error",str(error))
    def budgets(self):
        self.clear(); self.heading("Budgets","Set category limits and monitor spending.")
        panel=tk.Frame(self.content,bg=PANEL,padx=16,pady=16); panel.pack(fill="x",pady=(0,12))
        self.b_category=tk.StringVar(); self.b_amount=tk.StringVar()
        tk.Label(panel,text="Category",bg=PANEL).grid(row=0,column=0,padx=8)
        ttk.Entry(panel,textvariable=self.b_category,width=22).grid(row=0,column=1,padx=8)
        tk.Label(panel,text="Monthly limit ₹",bg=PANEL).grid(row=0,column=2,padx=8)
        ttk.Entry(panel,textvariable=self.b_amount,width=18).grid(row=0,column=3,padx=8)
        tk.Button(panel,text="Save budget",command=self.save_budget,bg=BLUE,fg="white",relief="flat",padx=14,pady=7).grid(row=0,column=4,padx=8)
        area=tk.Frame(self.content,bg=PANEL,padx=12,pady=12); area.pack(fill="both",expand=True)
        tree=ttk.Treeview(area,columns=("cat","limit","spent","left","used","status"),show="headings",height=14)
        for col,label in zip(("cat","limit","spent","left","used","status"),("Category","Budget","Spent","Remaining","Used","Status")):
            tree.heading(col,text=label); tree.column(col,width=125,anchor="w")
        a=self.analyzer()
        for x in a.budget_status():
            tree.insert("","end",values=(x["category"],currency(x["budget"]),currency(x["spent"]),
                currency(x["remaining"]),f'{x["percent"]:.1f}%',x["status"]))
        tree.pack(fill="both",expand=True)
        if not a.budgets: tk.Label(area,text="No budgets saved yet.",bg=PANEL,fg=MUTED).pack(anchor="w",pady=8)
    def save_budget(self):
        try:
            category=self.b_category.get().strip().title()
            self.repo.set_budget(Budget(category,parse_budget(self.b_amount.get())))
            messagebox.showinfo("Saved","Budget saved."); self.budgets()
        except ValidationError as error: messagebox.showerror("Invalid budget",str(error))
    def reports(self):
        self.clear(); self.heading("Reports & Insights","Interpret your financial records.")
        a=self.analyzer(); totals=a.totals()
        panel=tk.Frame(self.content,bg=PANEL,padx=18,pady=16); panel.pack(fill="x")
        tk.Label(panel,text="Financial summary",bg=PANEL,fg=TEXT,font=("Segoe UI",13,"bold")).pack(anchor="w")
        for key in ("income","expense","balance"):
            tk.Label(panel,text=key.title()+": "+currency(totals[key]),bg=PANEL,fg=TEXT).pack(anchor="w",pady=3)
        lower=tk.Frame(self.content,bg=BG); lower.pack(fill="both",expand=True,pady=12)
        left=tk.Frame(lower,bg=PANEL,padx=16,pady=14); left.pack(side="left",fill="both",expand=True,padx=(0,8))
        tk.Label(left,text="Category analysis",bg=PANEL,fg=TEXT,font=("Segoe UI",12,"bold")).pack(anchor="w")
        for cat,amount in a.by_category().items(): tk.Label(left,text=f"{cat}: {currency(amount)}",bg=PANEL,fg=TEXT).pack(anchor="w",pady=4)
        right=tk.Frame(lower,bg=PANEL,padx=16,pady=14); right.pack(side="left",fill="both",expand=True,padx=(8,0))
        tk.Label(right,text="Insights and alerts",bg=PANEL,fg=TEXT,font=("Segoe UI",12,"bold")).pack(anchor="w")
        for insight in a.insights(): tk.Label(right,text="• "+insight,bg=PANEL,fg=TEXT,wraplength=350,justify="left").pack(anchor="w",pady=5)
        trend=a.monthly_trend()
        text=" | ".join(f"{m}: {currency(v['expense'])} expenses" for m,v in trend.items()) or "No monthly data."
        tk.Label(self.content,text="Monthly trend: "+text,bg=BG,fg=MUTED,wraplength=850).pack(anchor="w",pady=8)
    def backup(self):
        folder=filedialog.askdirectory(title="Choose backup folder")
        if not folder: return
        try:
            paths=self.repo.backup(folder); messagebox.showinfo("Backup complete","Created:\n"+"\n".join(map(str,paths)))
        except OSError as error: messagebox.showerror("Backup failed",str(error))
    def export(self):
        path=filedialog.asksaveasfilename(defaultextension=".csv",filetypes=[("CSV","*.csv")],initialfile="transactions_export.csv")
        if not path: return
        try:
            items=self.repo.all_transactions(); self.repo.export(path,items)
            messagebox.showinfo("Export complete",f"Exported {len(items)} transactions.")
        except OSError as error: messagebox.showerror("Export failed",str(error))

def make_id():
    from datetime import datetime
    return datetime.now().strftime("TX%Y%m%d%H%M%S%f")

def main():
    window=tk.Tk(); BudgetManagerApp(window); window.mainloop()

if __name__=="__main__": main()
