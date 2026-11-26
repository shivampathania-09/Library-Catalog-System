# Library Catalog System

A comprehensive, object-oriented Python application designed for managing library collections, circulation workflows, book reservations, and catalog metadata. Built as an academic project for **MCA (Master of Computer Applications) - 1st Semester: Python Programming**.

---

## Table of Contents

- [Project Overview](#project-overview)
- [System Architecture](#system-architecture)
- [Directory Structure](#directory-structure)
- [Object-Oriented Programming (OOP) Concepts](#object-oriented-programming-oop-concepts)
  - [1. Encapsulation](#1-encapsulation)
  - [2. Inheritance](#2-inheritance)
  - [3. Polymorphism](#3-polymorphism)
  - [4. Method Overriding](#4-method-overriding)
- [Exception Handling & Resilience](#exception-handling--resilience)
- [Data Persistence & Seed Data](#data-persistence--seed-data)
- [How to Run the Application](#how-to-run-the-application)
- [Interactive CLI Walkthrough](#interactive-cli-walkthrough)
- [Automated Testing & Verification](#automated-testing--verification)

---

## Project Overview

The **Library Catalog System** provides a complete solution for modern library management. It offers patrons and librarians an interactive Command-Line Interface (CLI) backed by an in-memory catalog, robust circulation rules, and persistent JSON storage.

### Core Capabilities
- **Modular OOP Hierarchy**: Base `Book` domain model extended by specialized models for fiction, non-fiction, and reference materials.
- **Circulation Policy Enforcement**: Real-world library constraints (e.g., non-circulating reference works cannot be borrowed).
- **Multi-Field Search Engine**: Case-insensitive substring matching across title, author, genre, ISBN, sub-genre, subject area, and edition.
- **Resilient JSON Persistence**: Automatic serialization/deserialization with corrupted file detection and auto-recovery.
- **First-Run Seed Data**: Pre-populates 5 sample books (2 Fiction, 2 Non-Fiction, 1 Reference) when launched without existing data.

---

## System Architecture

The project follows a layered architectural design separating presentation, business logic, domain models, and persistence:

```mermaid
graph TD
    CLI["Presentation Layer<br/>(main.py - Interactive CLI)"]
    Catalog["Catalog & Controller Layer<br/>(src/catalog.py - LibraryCatalog)"]
    Exceptions["Exception Layer<br/>(src/exceptions.py - Custom Exceptions)"]
    Models["Domain Models Layer<br/>(src/models.py - Book Hierarchy)"]
    Storage[("Persistence Layer<br/>data/library_data.json")]

    CLI --> Catalog
    Catalog --> Models
    Catalog --> Exceptions
    Catalog --> Storage
    Models --> Exceptions
```

### Module Roles
1. **Presentation Layer (`main.py`)**: Runs the interactive user menu loop, validates input, and renders decorative output.
2. **Controller Layer (`src/catalog.py`)**: Manages the in-memory collection (`dict[str, Book]`), handles borrowing/returning transactions, and orchestrates JSON persistence.
3. **Domain Layer (`src/models.py`)**: Defines the book hierarchy, core attributes, and specialized behaviors.
4. **Exception Layer (`src/exceptions.py`)**: Defines custom library domain exceptions.
5. **Persistence Layer (`data/library_data.json`)**: Preserves book state and borrowing status across sessions.

---

## Directory Structure

```text
Library Catalog System(Project)/
│
├── main.py                      # Main entry point with interactive CLI
├── app.py                       # Modern interactive Streamlit web dashboard
├── test_catalog.py              # Functional verification suite (Auto-creation, Overriding, Persistence)
├── README.md                    # Project submission documentation
│
├── data/
│   └── library_data.json        # Persistent JSON data storage
│
├── src/
│   ├── __init__.py              # Package initialization and public exports
│   ├── models.py                # OOP domain models (Book and subclasses)
│   ├── catalog.py               # LibraryCatalog management and persistence
│   └── exceptions.py            # Custom domain exception hierarchy
│
└── tests/
    └── test_catalog.py          # Comprehensive unit test suite (10 test cases)
```

---

## Object-Oriented Programming (OOP) Concepts

This project demonstrates the four foundational pillars of Object-Oriented Programming in Python:

```mermaid
classDiagram
    class Book {
        +str title
        +str author
        +str genre
        +str isbn
        +bool is_available
        +check_availability() bool
        +update_availability(bool) bool
        +display_details() str
        +to_dict() dict
        +from_dict(dict)$ Book
    }

    class FictionBook {
        +str sub_genre
        +str target_age_group
        +display_details() str
        +to_dict() dict
    }

    class NonFictionBook {
        +str subject_area
        +display_details() str
        +to_dict() dict
    }

    class ReferenceBook {
        +str edition
        +update_availability(bool) bool
        +display_details() str
        +to_dict() dict
    }

    Book <|-- FictionBook : Inherits
    Book <|-- NonFictionBook : Inherits
    Book <|-- ReferenceBook : Inherits
```

### 1. Encapsulation

Encapsulation bundles data (attributes) and methods that operate on that data into unified classes, protecting internal state from direct, unregulated manipulation:

- **State Protection**: A book's circulation status (`is_available`) is guarded by public methods:
  - `check_availability()` acts as a safe read-only accessor.
  - `update_availability(status: bool)` acts as a controlled mutator that validates business rules.
- **Collection Protection**: In `LibraryCatalog`, internal storage is stored in `_books` (prefixed with `_` by Python convention). Callers interact with the collection exclusively through methods such as `add_book()`, `remove_book()`, `get_book()`, and `search_books()`, ensuring that indexing and data integrity constraints are maintained.

```python
# Encapsulated state modification via method
book = Book("Clean Code", "Robert C. Martin", "Technology", "978-0132350884")
is_open = book.check_availability()  # Returns True
book.update_availability(False)      # Safely marks as checked out
```

### 2. Inheritance

Inheritance facilitates code reusability by allowing specialized subclasses to inherit common attributes and behaviors from a generalized parent class:

- **Base Class (`Book`)**: Establishes universal book metadata:
  - `title: str`, `author: str`, `genre: str`, `isbn: str`, `is_available: bool`
  - Universal methods: `check_availability()`, `update_availability()`, `display_details()`, `to_dict()`, `from_dict()`.
- **Specialized Subclasses**:
  - `FictionBook`: Adds `sub_genre` (e.g., *Dystopian*, *Space Opera*) and `target_age_group` (e.g., *Young Adult*, *Adult*).
  - `NonFictionBook`: Adds `subject_area` (e.g., *Anthropology*, *Computer Science*).
  - `ReferenceBook`: Adds `edition` (e.g., *4th Edition*).

Each subclass calls `super().__init__(...)` to initialize inherited state, preventing boilerplate duplication:

```python
class FictionBook(Book):
    def __init__(self, title, author, genre, isbn, sub_genre, target_age_group, is_available=True):
        super().__init__(title, author, genre, isbn, is_available)
        self.sub_genre: str = sub_genre
        self.target_age_group: str = target_age_group
```

### 3. Polymorphism

Polymorphism allows objects of different classes to be treated through a uniform interface while exhibiting behaviors specific to their concrete types:

- **Uniform Output via `display_details()`**: When iterating over a heterogeneous collection containing `Book`, `FictionBook`, `NonFictionBook`, and `ReferenceBook` instances, calling `b.display_details()` automatically executes the correct version for that type without needing `isinstance()` branching:

```python
# Heterogeneous collection processed polymorphically
books: list[Book] = [fiction_book, nonfiction_book, reference_book]
for b in books:
    b.display_details()  # Invokes the specific class's formatted display
```

- **Polymorphic Serialization (`to_dict()`)**: Subclasses override `to_dict()` by calling `super().to_dict()` and augmenting the dictionary with their specific fields.
- **Factory Deserialization (`Book.from_dict()`)**: Dynamically inspects the `"type"` key from JSON and instantiates the exact subclass, restoring specialized behaviors.

### 4. Method Overriding

Method overriding occurs when a child class provides a custom implementation of a method already defined in its parent class:

- **Policy Enforcement in `ReferenceBook.update_availability()`**: Reference materials (encyclopedias, dictionaries) must remain in the library at all times. `ReferenceBook` overrides `update_availability()` to reject borrowing requests (`status=False`):

```python
class ReferenceBook(Book):
    def update_availability(self, status: bool) -> bool:
        """Override to prevent borrowing reference-only books."""
        if not status:
            print(f"[Circulation Notice] Action Denied: '{self.title}' is a reference-only book and cannot be borrowed.")
            return False
        self.is_available = True
        return True
```

- **Custom Display Formatting**: `FictionBook`, `NonFictionBook`, and `ReferenceBook` each override `display_details()` to present specialized attributes.

---

## Exception Handling & Resilience

The project implements a domain-specific exception hierarchy inheriting from `LibraryError` in [`src/exceptions.py`](file:///src/exceptions.py):

```mermaid
graph TD
    Exception["builtins.Exception"] --> LibraryError["LibraryError (Base Domain Exception)"]
    LibraryError --> BookNotFoundError["BookNotFoundError"]
    LibraryError --> BookAlreadyBorrowedError["BookAlreadyBorrowedError"]
    LibraryError --> BookNotBorrowedError["BookNotBorrowedError"]
    LibraryError --> ReferenceBookBorrowError["ReferenceBookBorrowError"]
    LibraryError --> DuplicateBookError["DuplicateBookError"]
    LibraryError --> CorruptedDataError["CorruptedDataError"]
```

### Edge Cases Handled

| Edge Case | Detection & Handling |
| :--- | :--- |
| **Borrowing an already borrowed book** | Detects `not book.check_availability()`. Disallows checkout, informs the user, or raises `BookAlreadyBorrowedError`. |
| **Borrowing a reference book** | Caught by `isinstance(book, ReferenceBook)` or overridden `update_availability(False)`. Rejects action and informs user. |
| **Returning an unborrowed book** | Detects `book.check_availability() == True`. Informs user that the book is already on the shelf, or raises `BookNotBorrowedError`. |
| **Adding duplicate ISBN** | Verifies `isbn in catalog`. Rejects duplicate insertion, preventing primary key collisions. |
| **Searching for non-existent books** | Normalizes query and gracefully returns an empty list (`[]`) with a clear notice. |
| **Corrupted or malformed JSON storage** | Catches `json.JSONDecodeError` and `KeyError`, reports diagnostic warnings, and initializes a clean catalog without crashing. |
| **Keyboard Interrupts** | Catches `KeyboardInterrupt` and `EOFError` (`Ctrl+C` / `Ctrl+D`), automatically saves data, and exits cleanly. |

---

## Data Persistence & Seed Data

### 1. JSON Persistence
Catalog data is stored in [`data/library_data.json`](file:///data/library_data.json). Every record includes:
- `type`: Concrete class name (`"Book"`, `"FictionBook"`, `"NonFictionBook"`, `"ReferenceBook"`)
- `title`, `author`, `genre`, `isbn`, `is_available`
- Subclass fields: `sub_genre`, `target_age_group`, `subject_area`, `edition`

### 2. Automatic Seed Data
When the system starts up for the first time (or if `library_data.json` is missing or empty), [`seed_initial_data()`](file:///main.py) automatically injects **5 sample books**:

1. **Fiction**: *The Great Gatsby* by F. Scott Fitzgerald (`978-0743273565`) — Sub-genre: Classic Tragedy, Audience: Adult
2. **Fiction**: *Dune* by Frank Herbert (`978-0441013593`) — Sub-genre: Science Fiction, Audience: Young Adult / Adult
3. **Non-Fiction**: *Sapiens: A Brief History of Humankind* by Yuval Noah Harari (`978-0062316097`) — Subject: Anthropology & World History
4. **Non-Fiction**: *Clean Code: Agile Software Craftsmanship* by Robert C. Martin (`978-0132350884`) — Subject: Computer Science & Engineering
5. **Reference**: *Encyclopedia of Computer Science* by Anthony Ralston (`978-0470842799`) — Edition: 4th Edition *(In-Library Reference Only)*

---

## How to Run the Application

### Prerequisites
- Python **3.8** or higher installed. Check version with:
  ```bash
  python --version
  ```

### 1. Launch the Interactive Web Dashboard (Streamlit)
To launch the modern visual dashboard in your browser:

```bash
streamlit run app.py
```
*Access the dashboard at `http://localhost:8501`.*

### 2. Launch the Console CLI
To run the interactive terminal-based interface:

```bash
python main.py
```

### 3. Run the Verification Tests
To run the root verification suite testing JSON auto-creation, method overriding, and borrow/return persistence:

```bash
python test_catalog.py
```

### 4. Run the Full Unit Test Suite
To execute all 10 unit tests covering operations, persistence, and edge cases:

```bash
python -m unittest discover tests
```

Expected output:
```text
..........
----------------------------------------------------------------------
Ran 10 tests in 0.070s

OK
```

---

## Interactive CLI Walkthrough

Upon starting `python main.py`, the main menu appears:

```text
================================================================================
                       LIBRARY CATALOG MANAGEMENT SYSTEM                        
                        College-Level Python MCA Project                        
================================================================================

================================================================================
                             MAIN MENU
================================================================================
  [1]  Add New Book
  [2]  Search Books
  [3]  List Available Books
  [4]  Borrow a Book
  [5]  Return a Book
  [6]  Remove a Book
  [7]  Exit Application
================================================================================
Enter your selection (1-7):
```

### Menu Options

#### `[1] Add New Book`
Prompts for book category (Fiction, Non-Fiction, Reference, Standard), ISBN, Title, Author, and category-specific metadata. Validates that the ISBN is unique before inserting.

#### `[2] Search Books`
Searches across all attributes (case-insensitive substring match). Displays matching books along with their circulation status.

#### `[3] List Available Books`
Prints an aligned table of all books currently available to borrow:

```text
========================================================================================
                           AVAILABLE BOOKS IN CATALOG
========================================================================================
ISBN               | Title                        | Author               | Type / Category
----------------------------------------------------------------------------------------
978-0743273565     | The Great Gatsby             | F. Scott Fitzgerald  | Fiction (Classic Tragedy)
978-0441013593     | Dune                         | Frank Herbert        | Fiction (Science Fiction)
978-0062316097     | Sapiens: A Brief History ... | Yuval Noah Harari    | Anthropology & World History
978-0132350884     | Clean Code: Agile Softwar... | Robert C. Martin     | Computer Science & Engineering
978-0470842799     | Encyclopedia of Computer ... | Anthony Ralston &... | Ref (4th Edition)
========================================================================================
Total Available Books: 5
```

#### `[4] Borrow a Book`
Enter an ISBN to borrow a title.
- If it is a **Reference Book**, checkout is denied with a circulation notice.
- If it is already borrowed, the user is notified.
- If valid, availability is updated to `False` and saved to JSON immediately.

#### `[5] Return a Book`
Enter an ISBN to check in a borrowed title. Availability returns to `True` and the JSON store is updated.

#### `[6] Remove a Book`
Prompts for an ISBN and requires explicit user confirmation (`yes/no`) before removing the record.

#### `[7] Exit Application`
Saves all pending catalog changes to storage and terminates cleanly.

---

## Automated Testing & Verification

The test suite in [`tests/test_catalog.py`](file:///tests/test_catalog.py) validates the core system:

| Test Case | Scenario Verified |
| :--- | :--- |
| `test_add_and_duplicate` | Validates addition and duplicate ISBN rejection (`DuplicateBookError`). |
| `test_remove_book` | Validates book removal and handling of non-existent ISBNs (`BookNotFoundError`). |
| `test_search_books` | Validates multi-field searching, empty query handling, and non-existent queries. |
| `test_display_available_books`| Confirms only books with `is_available == True` are displayed. |
| `test_borrow_and_return_cycle`| Validates checkout, preventing double-borrowing, and successful return. |
| `test_borrow_non_existent_book`| Validates error handling when borrowing uncataloged ISBNs. |
| `test_borrow_reference_book` | Ensures reference books cannot be borrowed and remain available in-library. |
| `test_json_persistence` | Validates JSON save/load cycles and preservation of concrete subclasses. |
| `test_corrupted_json_handling`| Verifies recovery and clean startup when encountering corrupted JSON syntax. |
| `test_corrupted_schema_handling`| Verifies handling of invalid JSON record schemas without crashing. |

---

## Academic Submission Details

- **Project Title**: Library Catalog System
- **Program**: Master of Computer Applications (MCA)
- **Course**: Python Programming (MCA 1st Semester)
- **Language**: Python 3.8+
- **Architecture**: Modular Object-Oriented Architecture (OOP)
