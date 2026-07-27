# Chat With Your Database Like you chat with an assistent

**Chat with your PostgreSQL database using Natural Language powered by AI and LangChain.**

**ChatWithDatabase** is a Python-based educational project that demonstrates how to combine **Generative AI**, **LangChain**, **PostgreSQL**, and **Retrieval-Augmented Generation (RAG)** to interact with a database using plain English instead of SQL.

This project is designed for developers, students, and AI enthusiasts who want to learn how Large Language Models (LLMs) can understand database schemas, generate SQL queries, and retrieve meaningful results through conversational interactions.

## Features

* Connect to a **PostgreSQL** database.
* Integrate with a local **Ollama** LLM (`llama3.2` in this project).
* Automatically inspect database schemas using **SQLAlchemy**.
* Use **Retrieval-Augmented Generation (RAG)** to provide the LLM with database context.
* Generate SQL queries from natural language questions.
* Execute **read-only (`SELECT`)** queries without writing a single line of SQL.
* Build AI-powered database assistants using **LangChain**.

> **Note:** This project is intended for learning and experimentation. It is **not production-ready**.

---

# What This Project Does

The application demonstrates an end-to-end AI workflow:

1. Connects to a PostgreSQL database.
2. Reads the database schema dynamically using SQLAlchemy.
3. Supplies schema information to the LLM using LangChain.
4. Converts user questions into SQL `SELECT` queries.
5. Executes the generated query.
6. Returns the query results in a conversational format.

The project uses the **Sakila Sample Database** for demonstration purposes.

---

# Project Structure

```
src/
│
├── chat_with_pgdb.py
│   Main conversational application.
│   - Builds prompts
│   - Invokes the LLM
│   - Generates SQL
│   - Executes queries
│   - Displays results
│
└── database/
    └── postgress.py
        PostgreSQL helper module responsible for:
        - Database connection
        - Schema inspection
        - SQL execution
```

---

# Requirements

* Python **3.10** or later
* PostgreSQL with the **Sakila** sample database installed
* Ollama running locally with the **llama3.2** model

---

# Python Dependencies

Install the required packages:

```bash
pip install sqlalchemy psycopg2-binary langchain-core langchain-ollama
```

Or install using a `requirements.txt` file.

Required packages:

* sqlalchemy
* psycopg2-binary
* langchain-core
* langchain-ollama

---

# Database Configuration

The application reads PostgreSQL connection settings from environment variables. Default values are defined in `src/database/postgress.py`.

| Environment Variable | Default Value                       |
| -------------------- | ----------------------------------- |
| `POSTGRES_USER`      | `aiuser`                            |
| `POSTGRES_PASSWORD`  | `PG%40i4s3r`                        |
| `POSTGRES_HOST`      | `127.0.0.1`                         |
| `POSTGRES_PORT`      | `5432`                              |
| `POSTGRES_DB`        | `sakiladb`                          |
| `DATABASE_URL`       | Optional connection string override |

Update these values to match your local PostgreSQL installation.

Example:

```powershell
$env:POSTGRES_USER = "aiuser"
$env:POSTGRES_PASSWORD = "PG@i4s3r"
$env:POSTGRES_HOST = "127.0.0.1"
$env:POSTGRES_PORT = "5432"
$env:POSTGRES_DB = "sakiladb"
```

---

# Running the Application

1. Start your PostgreSQL server.
2. Import the **Sakila** sample database.
3. Start **Ollama** locally.
4. Ensure the `llama3.2` model is available.
5. Run the application:

```bash
python src/chat_with_pgdb.py
```

6. Ask questions in plain English.
7. Type any of the following to exit:

```
Exit
Quit
Bye
Sayonara
```

---

# Sample Questions

Try asking questions like:

* Show me all movie categories.
* Show me the list of Action movies.
* Who are the lead actors in the movie **"WEREWOLF LOLA"**?
* Which movie category has the highest number of films?
* List the top 10 customers by total rentals.
* Which actor has appeared in the most movies?
* Show all movies released in the Comedy category.
* Which films are currently available for rent?
* List customers who have never rented a movie.
* Show the most frequently rented movies.

---

# Technologies Used

* Python
* PostgreSQL
* SQLAlchemy
* LangChain
* Ollama
* Llama 3.2
* Retrieval-Augmented Generation (RAG)

---

# Learning Objectives

This project will help you understand:

* Connecting Python applications to PostgreSQL.
* Database schema introspection using SQLAlchemy.
* Prompt engineering for SQL generation.
* Integrating LangChain with local LLMs.
* Applying Retrieval-Augmented Generation (RAG) for structured data.
* Building conversational AI applications.
* Safely executing AI-generated SQL in a controlled environment.

---

# Important Notes

* This project is built for educational purposes.
* Only **read-only (`SELECT`)** SQL queries are generated and executed.
* Prompt-based restrictions improve safety but should **not** be considered a replacement for production-grade security.
* The Sakila sample database is sourced from:
  https://github.com/sakiladb/postgres

---

# Future Improvements

* Support multiple database engines (MySQL, SQL Server, Oracle, SQLite).
* Query validation and SQL sanitization.
* Conversation memory for follow-up questions.
* Streaming AI responses.
* Web-based user interface.
* Docker support.
* Production-ready API endpoints.
* Authentication and role-based access control.

---

## Contributing

Contributions, suggestions, and improvements are always welcome. Feel free to fork the repository, submit issues, or create pull requests.

If you find this project useful, consider giving it a ⭐ on GitHub.

---

## License

This project is intended for educational and learning purposes.
