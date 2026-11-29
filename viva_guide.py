"""Viva preparation notes as executable Python data for the Batch 17 team."""
TEAM = {
    "Aryan Chauhan": ["Dashboard and app integration", "Activity 3: problem decomposition",
        "Activity 5: decision logic", "Explain Tkinter navigation and dashboard calculations"],
    "Naisha Sharma": ["Transaction entry, edit and delete", "Activity 6: object modelling",
        "Explain the Transaction dataclass and input validation"],
    "Apoorva": ["Budget setup and budget status", "Activity 4: data organization",
        "Explain dictionaries, CSV budget storage and the 80 percent warning rule"],
    "Naman": ["Reports, category totals and monthly trends", "Activity 7: data interpretation",
        "Explain aggregation, highest-spending category and financial insights"],
    "Abhay Singh Tomar": ["CSV persistence, backup, export and testing",
        "Explain CSVRepository, exception handling and test cases"]
}
QUESTIONS = [
    ("What is a class?", "A class is a blueprint used to create objects with data and behaviour."),
    ("Why use a dictionary for budgets?", "A dictionary maps each category name to its budget amount for quick lookup."),
    ("Why use CSV files?", "CSV is a simple tabular format that can be opened in spreadsheet software."),
    ("What is input validation?", "It checks user data before saving so invalid values do not corrupt records."),
    ("What is a dataclass?", "A dataclass reduces boilerplate when defining classes mainly used to store data."),
    ("What is the net balance?", "Net balance is total income minus total expenses."),
    ("What is aggregation?", "Aggregation combines many records into a summary such as expense totals by category."),
    ("What does try/except do?", "It catches expected errors and lets the program show a useful message."),
    ("What is a unit test?", "A unit test checks one small part of the program independently."),
    ("What is a GUI?", "A graphical user interface lets users interact through windows, buttons and forms.")
]
