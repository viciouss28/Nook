# Nook

**A folder-aware CLI task manager powered by PostgreSQL.**

Nook is a command-line task manager that organizes tasks according to your project directory structure. Manage tasks directly from your terminal while keeping them scoped to their respective folders.

## Features

- **Folder-specific tasks** — Organize tasks according to your project directories.
- **Recursive task management** — View tasks across all folders in a project.
- **PostgreSQL storage** — Store tasks in a relational database.
- **Project isolation** — Each Nook project gets its own PostgreSQL schema.
- **Task management** — Add, view, update, complete and delete tasks.
- **Task statistics** — Track pending and completed tasks.
- **Database migrations** — Manage database changes using Alembic.

## Tech Stack

- Python 3.12+
- Typer
- Rich
- PostgreSQL
- SQLAlchemy
- Psycopg 3
- Alembic

## Getting Started

### Prerequisites

- Python 3.12 or higher
- PostgreSQL
- [uv](https://docs.astral.sh/uv/)

### Installation

Clone the repository:

```bash
git clone https://github.com/viciouss28/Nook.git
cd Nook
```

Install dependencies:

```bash
uv sync
```

### Database Configuration

Create a `.env` file and configure your PostgreSQL connection:

```env
NOOK_DATABASE_URL=postgresql+psycopg://username:password@localhost:5432/nook_db
```

Replace the example credentials with your PostgreSQL database details.

### Initialize Nook

Navigate to the directory where you want to manage tasks:

```bash
nook init
```

Start managing tasks:

```bash
nook add "Complete project documentation"
nook get
nook status
```

## Documentation

For detailed installation instructions, database configuration, command references, folder-scoping behavior, and internal architecture, see:

**[Nook Documentation](DOCUMENTATION.md)**

## License

Nook is released under the [MIT License](LICENSE).

Copyright (c) 2026 Rishika Kaur.

## Author

**Rishika Kaur**

[GitHub Repository](https://github.com/viciouss28/Nook)