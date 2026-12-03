# AccuKnox — AI Security Engineer Trainee Assessment

**Candidate:** Mehul Bharat Chavan  
**Role:** AI Security Engineer Trainee  

This repository contains my complete submission for Problem Statements 1, 2, and 3, structured for clean reproducibility with a security-first engineering approach (parameterized queries, input validation, idempotent database writes, and defense-in-depth LLM design).

---

## Repository Navigation

| Section | Deliverable | Direct Link |
| :--- | :--- | :--- |
| **Problem Statement 1 (Q1)** | REST API Data Retrieval → SQLite (`books_to_sqlite.py`) | [Task 1 Folder](./problem_statement_1/task1_books_api/) |
| **Problem Statement 1 (Q2)** | Student Scores API → Average Calculation & Bar Chart | [Task 2 Folder](./problem_statement_1/task2_student_scores/) |
| **Problem Statement 1 (Q3)** | CSV Validation & Import → SQLite (`csv_to_sqlite.py`) | [Task 3 Folder](./problem_statement_1/task3_csv_to_sqlite/) |
| **Problem Statement 1 (Q4 & Q5)** | Most Complex Python & Database Code Links | [complex_code_links.md](./problem_statement_1/complex_code_links.md) |
| **Assignment 2 (Q1–Q3)** | Self-Ratings, LLM Chatbot Architecture & Vector DB Analysis | [responses.md](./assignment_2/responses.md) |
| **Assignment 3** | Proudest Project Link + 3 Lines on Why It's Hard | [project_showcase.md](./assignment_3/project_showcase.md) |
| **Compiled PDF** | Full formatted submission document | [Mehul_Bharat_Chavan_AI_Security_Assignment.pdf](./Mehul_Bharat_Chavan_AI_Security_Assignment.pdf) |

---

## Documented Assumptions & Security Decisions

* **Task 1 (Books API):** Uses the live, no-auth [Open Library Search API](https://openlibrary.org/search.json) querying `"artificial intelligence"` with an explicit 10-second timeout and polite `User-Agent` header. Uses parameterized SQL (`?` placeholders) to prevent SQL injection and a composite `UNIQUE(title, author, publication_year)` constraint with `INSERT OR IGNORE` for idempotent re-runs.
* **Task 2 (Student Scores API):** Because no fixed endpoint was specified, the script accepts any external REST endpoint via `--api-url` and defaults to a built-in ephemeral local HTTP REST server (`127.0.0.1`) so reviewers can execute a live HTTP `GET` request offline without fragile third-party mock dependencies. Strictly validates score types and bounds (`0–100`), explicitly rejecting Python booleans.
* **Task 3 (CSV to SQLite):** Includes a sample dataset (`sample_users.csv`) containing intentionally malformed records (missing name, invalid email, case-insensitive duplicate email, and an apostrophe in a valid name) to demonstrate schema validation, regex email checks, safe parameterized batch inserts, and non-crashing row-level error logging.

---

## How to Run Locally

```bash
# 1. Clone the repository
git clone [https://github.com/mehulchavan11/accuknox-ai-security-assignment.git](https://github.com/mehulchavan11/accuknox-ai-security-assignment.git)
cd accuknox-ai-security-assignment

# 2. Create and activate a virtual environment
python -m venv venv
# Windows:
.\venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run Problem Statement 1 scripts
python problem_statement_1/task1_books_api/books_to_sqlite.py
python problem_statement_1/task2_student_scores/scores_visualization.py
python problem_statement_1/task3_csv_to_sqlite/csv_to_sqlite.py
```

---

## Sample Outputs

### Task 1 — Live Books API to SQLite (Idempotent Run)
![Task 1 Output](./problem_statement_1/task1_books_api/sample_output.png)

### Task 2 — Student Test Scores vs. Class Average
![Task 2 Bar Chart](./problem_statement_1/task2_student_scores/student_scores_chart.png)

### Task 3 — Validated CSV Import to SQLite
![Task 3 Output](./problem_statement_1/task3_csv_to_sqlite/sample_output.png)