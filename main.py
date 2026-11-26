"""Main entry point for the Library Catalog System.

Provides an interactive Command-Line Interface (CLI) for library patrons and administrators
to manage the collection, search titles, handle lending operations, and automatically
seed sample data on first run.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

from src.catalog import LibraryCatalog
from src.models import Book, FictionBook, NonFictionBook, ReferenceBook

DATA_FILEPATH = Path("data/library_data.json")
BANNER_WIDTH = 80


def print_header(title: str, subtitle: Optional[str] = None) -> None:
    """Print a decorative header banner.

    Args:
        title (str): Main heading text.
        subtitle (str, optional): Subheading or section description.
    """
    print("\n" + "=" * BANNER_WIDTH)
    print(f"{title:^{BANNER_WIDTH}}")
    if subtitle:
        print(f"{subtitle:^{BANNER_WIDTH}}")
    print("=" * BANNER_WIDTH)


def print_section(title: str) -> None:
    """Print a section divider banner.

    Args:
        title (str): Section title.
    """
    print("\n" + "-" * BANNER_WIDTH)
    print(f" {title.upper()} ".center(BANNER_WIDTH, "-"))
    print("-" * BANNER_WIDTH)


def seed_initial_data(catalog: LibraryCatalog, data_file: Path) -> bool:
    """Pre-populate the catalog with 5 sample books if the data file does not exist or is empty.

    Initializes:
    - 2 Fiction Books
    - 2 Non-Fiction Books
    - 1 Reference Book

    Args:
        catalog (LibraryCatalog): The catalog instance to populate.
        data_file (Path): Path to the persistence JSON file.

    Returns:
        bool: True if initial seeding took place, False otherwise.
    """
    # Check if catalog has no books (either file was missing or empty)
    if len(catalog) == 0:
        print("\n" + "*" * BANNER_WIDTH)
        print(" [FIRST-RUN SETUP] No existing catalog data detected.".center(BANNER_WIDTH))
        print(" Seeding catalog with 5 curated books (2 Fiction, 2 Non-Fiction, 1 Reference)...".center(BANNER_WIDTH))
        print("*" * BANNER_WIDTH)

        sample_books = [
            # 2 Fiction Books
            FictionBook(
                title="The Great Gatsby",
                author="F. Scott Fitzgerald",
                genre="Fiction",
                isbn="978-0743273565",
                sub_genre="Classic Tragedy",
                target_age_group="Adult",
            ),
            FictionBook(
                title="Dune",
                author="Frank Herbert",
                genre="Fiction",
                isbn="978-0441013593",
                sub_genre="Science Fiction",
                target_age_group="Young Adult / Adult",
            ),
            # 2 Non-Fiction Books
            NonFictionBook(
                title="Sapiens: A Brief History of Humankind",
                author="Yuval Noah Harari",
                genre="Non-Fiction",
                isbn="978-0062316097",
                subject_area="Anthropology & World History",
            ),
            NonFictionBook(
                title="Clean Code: Agile Software Craftsmanship",
                author="Robert C. Martin",
                genre="Non-Fiction",
                isbn="978-0132350884",
                subject_area="Computer Science & Engineering",
            ),
            # 1 Reference Book
            ReferenceBook(
                title="Encyclopedia of Computer Science",
                author="Anthony Ralston & Edwin D. Reilly",
                genre="Reference",
                isbn="978-0470842799",
                edition="4th Edition",
            ),
        ]

        for book in sample_books:
            catalog.add_book(book)

        catalog.save_to_json(str(data_file))
        print(f"\n[Success] 5 sample books pre-populated and saved to '{data_file}'.\n")
        return True

    return False


def get_non_empty_input(prompt: str) -> str:
    """Prompt the user until non-empty input is provided.

    Args:
        prompt (str): Prompt to display to the user.

    Returns:
        str: Cleaned, non-empty user input string.
    """
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("  [!] Input cannot be empty. Please enter a valid value.")


def handle_add_book(catalog: LibraryCatalog) -> None:
    """Handle the interactive workflow to add a new book to the catalog.

    Supports adding standard, fiction, non-fiction, or reference books.

    Args:
        catalog (LibraryCatalog): The active catalog instance.
    """
    print_section("Option 1: Add New Book to Catalog")
    print("Select Book Category:")
    print("  [1] Fiction Book      (with Sub-Genre & Target Age Group)")
    print("  [2] Non-Fiction Book  (with Academic / Domain Subject Area)")
    print("  [3] Reference Book    (In-Library Consultation Only, with Edition)")
    print("  [4] Standard Book     (General Collection)")
    print("  [C] Cancel and return to main menu")

    choice = input("\nEnter category choice (1-4 or C): ").strip().upper()

    if choice in ("C", "CANCEL"):
        print("[Notice] Operation cancelled. Returning to main menu.")
        return

    if choice not in ("1", "2", "3", "4"):
        print("[!] Invalid category selection. Returning to main menu.")
        return

    print("\nPlease enter book details:")
    isbn = get_non_empty_input("  * ISBN (Unique ID) : ")

    if isbn in catalog:
        existing = catalog.get_book(isbn)
        title_hint = existing.title if existing else "Unknown"
        print(f"\n[!] Error: A book with ISBN '{isbn}' already exists ('{title_hint}').")
        print("    Every book must have a unique ISBN.")
        return

    title = get_non_empty_input("  * Title             : ")
    author = get_non_empty_input("  * Author            : ")

    new_book: Book
    if choice == "1":
        genre = input("  * Genre [Default: Fiction]: ").strip() or "Fiction"
        sub_genre = get_non_empty_input("  * Sub-Genre (e.g. Sci-Fi, Mystery): ")
        target_age = get_non_empty_input("  * Target Age Group (e.g. Adult, YA): ")
        new_book = FictionBook(
            title=title,
            author=author,
            genre=genre,
            isbn=isbn,
            sub_genre=sub_genre,
            target_age_group=target_age,
        )

    elif choice == "2":
        genre = input("  * Genre [Default: Non-Fiction]: ").strip() or "Non-Fiction"
        subject_area = get_non_empty_input("  * Subject Area (e.g. History, AI): ")
        new_book = NonFictionBook(
            title=title,
            author=author,
            genre=genre,
            isbn=isbn,
            subject_area=subject_area,
        )

    elif choice == "3":
        genre = input("  * Genre [Default: Reference]: ").strip() or "Reference"
        edition = get_non_empty_input("  * Edition (e.g. 3rd Edition, 2024): ")
        new_book = ReferenceBook(
            title=title,
            author=author,
            genre=genre,
            isbn=isbn,
            edition=edition,
        )

    else:
        genre = get_non_empty_input("  * Genre (e.g. Biography, Tech): ")
        new_book = Book(
            title=title,
            author=author,
            genre=genre,
            isbn=isbn,
        )

    success = catalog.add_book(new_book)
    if success:
        print("\n[Feedback] Book added successfully! Summary:")
        new_book.display_details()
    else:
        print("\n[!] Failed to add book to the catalog.")


def handle_search_books(catalog: LibraryCatalog) -> None:
    """Handle interactive search across the library collection.

    Args:
        catalog (LibraryCatalog): The active catalog instance.
    """
    print_section("Option 2: Search Catalog")
    query = input("Enter search term (title, author, genre, ISBN, or subject): ").strip()

    if not query:
        print("[!] Search query cannot be empty.")
        return

    matches = catalog.search_books(query)

    if matches:
        print(f"\n[Search Results] Found {len(matches)} matching book(s):")
        for idx, book in enumerate(matches, start=1):
            status = "AVAILABLE" if book.check_availability() else "BORROWED / UNAVAILABLE"
            print(f"\n[{idx}] {book.title}")
            print(f"     Author       : {book.author}")
            print(f"     ISBN         : {book.isbn}")
            print(f"     Category     : {book.__class__.__name__} ({book.genre})")
            print(f"     Circulation  : {status}")
            if isinstance(book, FictionBook):
                print(f"     Sub-Genre    : {book.sub_genre} | Audience: {book.target_age_group}")
            elif isinstance(book, NonFictionBook):
                print(f"     Subject Area : {book.subject_area}")
            elif isinstance(book, ReferenceBook):
                print(f"     Edition      : {book.edition} (Reference Only)")
    else:
        print(f"\n[Search Feedback] No records found matching '{query}'.")


def handle_list_available_books(catalog: LibraryCatalog) -> None:
    """Handle displaying all currently available books in the catalog.

    Args:
        catalog (LibraryCatalog): The active catalog instance.
    """
    print_section("Option 3: List Available Books")
    available_books = catalog.display_available_books()
    print(f"[Catalog Status] {len(available_books)} available out of {len(catalog)} total book(s).")


def handle_borrow_book(catalog: LibraryCatalog) -> None:
    """Handle interactive book borrowing.

    Args:
        catalog (LibraryCatalog): The active catalog instance.
    """
    print_section("Option 4: Borrow a Book")
    isbn = input("Enter ISBN of the book to borrow: ").strip()

    if not isbn:
        print("[!] ISBN cannot be empty.")
        return

    book = catalog.get_book(isbn)
    if book is None:
        print(f"[!] Error: Book with ISBN '{isbn}' does not exist in the catalog.")
        return

    success = catalog.borrow_book(isbn)
    if success:
        print(f"[Feedback] Checkout complete! You have borrowed '{book.title}'. Please return it on time.")
    else:
        print(f"[Feedback] Checkout denied for '{book.title}'.")


def handle_return_book(catalog: LibraryCatalog) -> None:
    """Handle interactive book returning.

    Args:
        catalog (LibraryCatalog): The active catalog instance.
    """
    print_section("Option 5: Return a Borrowed Book")
    isbn = input("Enter ISBN of the book being returned: ").strip()

    if not isbn:
        print("[!] ISBN cannot be empty.")
        return

    book = catalog.get_book(isbn)
    if book is None:
        print(f"[!] Error: Book with ISBN '{isbn}' does not exist in the catalog.")
        return

    success = catalog.return_book(isbn)
    if success:
        print(f"[Feedback] Checkin complete! '{book.title}' has been successfully returned.")
    else:
        print(f"[Feedback] Return not processed for '{book.title}'.")


def handle_remove_book(catalog: LibraryCatalog) -> None:
    """Handle interactive book removal with confirmation.

    Args:
        catalog (LibraryCatalog): The active catalog instance.
    """
    print_section("Option 6: Remove Book from Catalog")
    isbn = input("Enter ISBN of the book to remove: ").strip()

    if not isbn:
        print("[!] ISBN cannot be empty.")
        return

    book = catalog.get_book(isbn)
    if book is None:
        print(f"[!] Error: Book with ISBN '{isbn}' was not found in the catalog.")
        return

    confirm = input(
        f"Are you sure you want to permanently delete '{book.title}' by {book.author}? (yes/no): "
    ).strip().lower()

    if confirm in ("y", "yes"):
        success = catalog.remove_book(isbn)
        if success:
            print(f"[Feedback] Successfully removed '{book.title}' (ISBN: {isbn}) from the catalog.")
        else:
            print(f"[!] Failed to remove book with ISBN '{isbn}'.")
    else:
        print("[Notice] Deletion cancelled. Book was not removed.")


def main() -> None:
    """Main application loop running the interactive CLI."""
    print_header("LIBRARY CATALOG MANAGEMENT SYSTEM", "College-Level Python MCA Project")

    # Initialize catalog and load persisted data
    catalog = LibraryCatalog(data_filepath=str(DATA_FILEPATH), auto_save=True)

    # Pre-populate sample books on first run if catalog is empty
    seed_initial_data(catalog, DATA_FILEPATH)

    while True:
        print("\n" + "=" * BANNER_WIDTH)
        print("                             MAIN MENU")
        print("=" * BANNER_WIDTH)
        print("  [1]  Add New Book")
        print("  [2]  Search Books")
        print("  [3]  List Available Books")
        print("  [4]  Borrow a Book")
        print("  [5]  Return a Book")
        print("  [6]  Remove a Book")
        print("  [7]  Exit Application")
        print("=" * BANNER_WIDTH)

        try:
            choice = input("Enter your selection (1-7): ").strip()

            if choice == "1":
                handle_add_book(catalog)
            elif choice == "2":
                handle_search_books(catalog)
            elif choice == "3":
                handle_list_available_books(catalog)
            elif choice == "4":
                handle_borrow_book(catalog)
            elif choice == "5":
                handle_return_book(catalog)
            elif choice == "6":
                handle_remove_book(catalog)
            elif choice == "7":
                print_header(
                    "THANK YOU FOR USING THE LIBRARY CATALOG SYSTEM",
                    "All changes have been saved to storage. Goodbye!",
                )
                break
            else:
                print("\n[!] Invalid choice. Please enter a number between 1 and 7.")

        except (KeyboardInterrupt, EOFError):
            print("\n\n[Session Interrupted] Saving data and exiting gracefully...")
            catalog.save_to_json()
            print_header("GOODBYE", "Catalog state preserved.")
            sys.exit(0)


if __name__ == "__main__":
    main()
