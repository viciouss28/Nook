# Nook Documentation

This document explains how to install, configure, use, and understand Nook.

## Table of Contents

- [Overview](#overview)
- [Requirements](#requirements)
- [Installation](#installation)
- [Database Configuration](#database-configuration)
- [Initializing a Nook Project](#initializing-a-nook-project)
- [How Folder-Based Task Management Works](#how-folder-based-task-management-works)
- [Command Reference](#command-reference)
- [Database Design](#database-design)
- [Project Architecture](#project-architecture)
- [Development and Testing](#development-and-testing)

---

## Overview

Nook is a folder-aware command-line task manager built with Python and PostgreSQL.

Unlike traditional task managers that maintain one global task list, Nook organizes tasks according to the directory from which a command is executed.

Each initialized Nook project has its own PostgreSQL schema. Within that project, tasks are associated with their respective folder paths.

This allows developers to manage tasks independently in different parts of a project while retaining the ability to view all tasks recursively.

## Requirements

- Python 3.12 or higher
- PostgreSQL
- Git
- uv package manager

A running PostgreSQL server and an accessible database are required before initializing a Nook project.

## Installation

Clone the repository:

```bash
git clone https://github.com/viciouss28/Nook.git
cd Nook
```

Install the project dependencies:

```bash
uv sync
```

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Verify the CLI:

```bash
nook --help
```

## Database Configuration

Nook uses PostgreSQL as its database and SQLAlchemy for database connectivity.

Psycopg 3 acts as the PostgreSQL driver.

### Create a PostgreSQL database

Open the PostgreSQL shell:

```bash
sudo -u postgres psql
```

Create a database user:

```sql
CREATE USER nook_user WITH PASSWORD 'your_password';
```

Create a database:

```sql
CREATE DATABASE nook_db OWNER nook_user;
```

Exit the PostgreSQL shell:

```sql
\q
```

### Configure the connection URL

Create a `.env` file in the directory from which Nook loads its environment configuration.

Add:

```env
NOOK_DATABASE_URL=postgresql+psycopg://nook_user:your_password@localhost:5432/nook_db
```

Replace the username, password, host, port, and database name with your actual PostgreSQL connection details.

Do not commit `.env` to Git. It contains database credentials.

Nook also supports supplying `NOOK_DATABASE_URL` directly through the environment.

## Initializing a Nook Project

Navigate to the directory where you want to manage tasks:

```bash
mkdir my-project
cd my-project
```

Initialize Nook:

```bash
nook init
```

During initialization, Nook:

- Checks whether a Nook project already exists in the current directory or an ancestor.
- Creates a `.nook` directory.
- Generates a unique PostgreSQL schema name.
- Creates a `config.toml` file.
- Creates the PostgreSQL schema.
- Runs Alembic migrations to initialize the database tables.

After successful initialization, the directory looks like:

```text
my-project/
└── .nook/
    └── config.toml
```

The configuration file contains project information:

```toml
[project]
name = "my-project"
version = "1"
schema = "nook_my_project_generatedid"
```

The schema name is generated automatically and is unique to the initialized project.

## How Folder-Based Task Management Works

Nook identifies the active project by searching the current directory and its parent directories for a `.nook` folder.

It then determines the current folder's relative path from the project root. This path is used as the task scope.

### Example directory structure

```text
my-project/
├── .nook/
│   └── config.toml
├── backend/
│   ├── api/
│   └── database/
└── frontend/
```

Suppose tasks are created in different directories:

```bash
# From the project root
nook add "Prepare project plan"

# From backend/
nook add "Implement API"

# From backend/api/
nook add "Create authentication endpoint"

# From frontend/
nook add "Build dashboard"
```

Each task is associated with the directory where it was created.

### Exact-scope behavior

Running:

```bash
nook get
```

displays only tasks belonging to the current directory.

For example, running `nook get` inside `backend/` displays tasks scoped to `backend/`, not tasks from `backend/api/`.

### Recursive behavior

Running:

```bash
nook get -r
```

displays tasks from all folders within the initialized project.

The recursive option is also available for:

```bash
nook status -r
```

and:

```bash
nook delete --all -r
```

### Project isolation

Each initialized Nook project has its own PostgreSQL schema.

All tasks belonging to that project are stored in that schema, with `scope_path` identifying their respective directories.

This keeps different Nook projects isolated even when they use the same PostgreSQL database.

## Command Reference

### `nook init`

Initialize a Nook project in the current directory.

```bash
nook init
```

Creates the `.nook` directory, generates project configuration, creates its PostgreSQL schema, and runs migrations.

### `nook add`

Add a new task.

```bash
nook add "Task title"
```

Add a task with a description:

```bash
nook add "Build API" -d "Implement backend API endpoints"
```

| Argument / Option | Description |
|---|---|
| `title` | Required task title |
| `-d`, `--description` | Optional task description |

### `nook get`

Display tasks in the current directory scope.

```bash
nook get
```

Display tasks from all project folders:

```bash
nook get -r
```

| Option | Description |
|---|---|
| `-r`, `--recursive` | Include tasks from all project folders |

### `nook complete`

Complete tasks using their IDs:

```bash
nook complete 1
```

Complete multiple tasks:

```bash
nook complete 1 2 3
```

Complete a task by title:

```bash
nook complete --title "Build API"
```

| Argument / Option | Description |
|---|---|
| `task_ids` | One or more task IDs |
| `-t`, `--title` | Task title to complete |

### `nook update`

Update an existing task using its ID.

Change the title:

```bash
nook update 1 --title "Updated task title"
```

Change the description:

```bash
nook update 1 -d "Updated task description"
```

| Argument / Option | Description |
|---|---|
| `task_id` | Required task ID |
| `-t`, `--title` | New task title |
| `-d`, `--description` | New task description |

### `nook delete`

Delete tasks using their IDs:

```bash
nook delete 1
```

Delete a task by title:

```bash
nook delete --title "Build API"
```

Delete all tasks in the current directory scope:

```bash
nook delete --all
```

Delete all tasks recursively:

```bash
nook delete --all -r
```

Skip deletion confirmation:

```bash
nook delete --all -r -y
```

| Argument / Option | Description |
|---|---|
| `task_ids` | One or more task IDs |
| `-t`, `--title` | Task title to delete |
| `--all` | Delete all tasks in the selected scope |
| `-r`, `--recursive` | Include tasks from all project folders |
| `-y`, `--yes` | Skip deletion confirmation |

### `nook status`

Display task statistics for the current directory scope:

```bash
nook status
```

Display statistics for the entire project:

```bash
nook status -r
```

| Option | Description |
|---|---|
| `-r`, `--recursive` | Include statistics from all project folders |

### `nook version`

Display the installed Nook version:

```bash
nook version
```

---

## Database Design

Nook uses PostgreSQL with SQLAlchemy ORM.

### Project-level schema isolation

Each initialized project receives a unique PostgreSQL schema.

For example:

```text
PostgreSQL Database
│
├── nook_project_a_12345678
│   ├── alembic_version
│   └── tasks
│
└── nook_project_b_87654321
    ├── alembic_version
    └── tasks
```

This design allows multiple Nook projects to share a PostgreSQL database without mixing their task data.

### Schema selection

Nook reads the schema name from the project's `.nook/config.toml`.

SQLAlchemy connections configure PostgreSQL's `search_path` to use the active project schema, followed by `public`.

### Task model

The task model contains:

| Column | Purpose |
|---|---|
| `id` | Unique task identifier |
| `title` | Task title |
| `description` | Optional task description |
| `status` | Task completion status |
| `scope_path` | Relative directory path associated with the task |
| `created_at` | Task creation timestamp |
| `updated_at` | Last update timestamp |

### Database migrations

Nook uses Alembic to manage database schema changes.

During project initialization, migrations are applied to create the required tables and migration tracking information.

## Project Architecture

Nook follows a modular architecture that separates project management, database access, business logic, and command-line interaction.

```text
src/nook/
│
├── core/  
│   ├── config.py
│   ├── context.py
│   ├── initializer.py
│   └── project.py
│
├── db/
│   ├── base.py
│   ├── engine.py
│   ├── migrate.py
│   ├── schema.py
│   └── session.py
│
├── migrations/
│   └── versions/
│
├── models/
│   └── task.py
│
├── repositories/
│   └── task_repo.py
│
├── services/
│   └── task_service.py
│
└── main.py
```

### Core

Responsible for project initialization, configuration loading, project-root detection, and determining the current directory scope.

### Database

Handles PostgreSQL connections, SQLAlchemy engine creation, session management, schema creation, and migration execution.

### Models

Defines the SQLAlchemy database models, including the Task model.

### Repositories

Contains database operations such as creating, retrieving, updating, completing, and deleting tasks.

### Services

Implements task-related business logic and coordinates repository operations.

### Migrations

Contains Alembic migration configuration and version files.

### CLI entry point

`main.py` defines the Typer application and exposes Nook commands.

## Development and Testing

Clone the repository and install dependencies:

```bash
git clone https://github.com/viciouss28/Nook.git
cd Nook
uv sync
```

Run the complete test suite:

```bash
uv run pytest -v
```

Build the distribution packages:

```bash
uv build
```

The build produces a source distribution and a wheel inside the `dist/` directory.

## License

Nook is released under the MIT License.

Copyright (c) 2026 Rishika Kaur.

See [LICENSE](LICENSE) for the complete license text.

## Repository

[https://github.com/viciouss28/Nook](https://github.com/viciouss28/Nook)