"""Library catalog management and JSON persistence.

This module provides the LibraryCatalog class for managing the collection of books,
processing lending operations (borrow/return), searching across catalog metadata,
and persisting state to JSON storage with robust error handling.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Iterator, List, Optional

from .exceptions import (
    BookAlreadyBorrowedError,
    BookNotBorrowedError,
    BookNotFoundError,
    CorruptedDataError,
    DuplicateBookError,
    LibraryError,
    ReferenceBookBorrowError,
)
from .models import Book, FictionBook, NonFictionBook, ReferenceBook


class LibraryCatalog:
    """Manages an in-memory collection of books with JSON persistence.

    Attributes:
        data_filepath (Path): Path to the JSON data storage file.
        auto_save (bool): If True, automatically persists changes after modifying operations.
        raise_errors (bool): If True, raises custom exceptions on domain errors instead
                             of solely logging notices and returning False.
    """

    def __init__(
        self,
        data_filepath: str = "data/library_data.json",
        auto_save: bool = True,
        raise_errors: bool = False,
    ) -> None:
        """Initialize the LibraryCatalog.

        Loads existing catalog data from `data_filepath` on startup if the file exists.

        Args:
            data_filepath (str, optional): Relative or absolute path to JSON storage.
                Defaults to "data/library_data.json".
            auto_save (bool, optional): Automatically save on catalog mutations.
                Defaults to True.
            raise_errors (bool, optional): Raise custom LibraryError subclasses on domain errors.
                Defaults to False.
        """
        self.data_filepath: Path = Path(data_filepath)
        self.auto_save: bool = auto_save
        self.raise_errors: bool = raise_errors
        self._books: Dict[str, Book] = {}

        # Automatically load catalog on startup if the persistence file exists
        if self.data_filepath.exists():
            self.load_from_json(str(self.data_filepath))

    def _should_raise(self, method_override: Optional[bool]) -> bool:
        """Determine whether an error condition should raise an exception."""
        if method_override is not None:
            return method_override
        return self.raise_errors

    def add_book(self, book: Book, raise_errors: Optional[bool] = None) -> bool:
        """Add a new book to the library catalog.

        Args:
            book (Book): Book, FictionBook, NonFictionBook, or ReferenceBook instance.
            raise_errors (bool, optional): Override catalog-level exception behavior.

        Returns:
            bool: True if successfully added, False if duplicate or invalid.

        Raises:
            TypeError: If the argument is not an instance of Book.
            DuplicateBookError: If a book with the same ISBN already exists and raising is enabled.
        """
        if not isinstance(book, Book):
            raise TypeError(f"Expected a Book instance, received '{type(book).__name__}'")

        clean_isbn = book.isbn.strip()
        if clean_isbn in self._books:
            existing = self._books[clean_isbn]
            print(
                f"[Catalog Error] Cannot add: Book with ISBN '{clean_isbn}' already exists "
                f"('{existing.title}' by {existing.author})."
            )
            if self._should_raise(raise_errors):
                raise DuplicateBookError(
                    f"A book with ISBN '{clean_isbn}' is already registered in the catalog."
                )
            return False

        self._books[clean_isbn] = book
        print(f"[Catalog] Added '{book.title}' (ISBN: {clean_isbn}) to the catalog.")

        if self.auto_save:
            self.save_to_json()
        return True

    def remove_book(self, isbn: str, raise_errors: Optional[bool] = None) -> bool:
        """Remove a book from the catalog by its ISBN.

        Args:
            isbn (str): Unique ISBN of the book to remove.
            raise_errors (bool, optional): Override catalog-level exception behavior.

        Returns:
            bool: True if removed successfully, False if not found.

        Raises:
            BookNotFoundError: If the book does not exist and raising is enabled.
        """
        clean_isbn = isbn.strip()
        if clean_isbn not in self._books:
            print(f"[Catalog Error] Cannot remove: Book with ISBN '{isbn}' was not found.")
            if self._should_raise(raise_errors):
                raise BookNotFoundError(f"Book with ISBN '{isbn}' not found in catalog.")
            return False

        removed = self._books.pop(clean_isbn)
        print(f"[Catalog] Removed '{removed.title}' (ISBN: {clean_isbn}) from the catalog.")

        if self.auto_save:
            self.save_to_json()
        return True

    def get_book(self, isbn: str) -> Optional[Book]:
        """Retrieve a book by its ISBN without removing it.

        Args:
            isbn (str): Unique ISBN to look up.

        Returns:
            Optional[Book]: The Book instance if found, None otherwise.
        """
        return self._books.get(isbn.strip())

    def search_books(self, query: str) -> List[Book]:
        """Search books across title, author, genre, ISBN, and subclass attributes.

        Handles edge cases such as empty queries or non-existent book searches.

        Args:
            query (str): Search term.

        Returns:
            List[Book]: Matching Book instances (empty list if no matches found).
        """
        if not query or not query.strip():
            print("[Search Notice] Query is empty. Please provide a search term.")
            return []

        q = query.strip().lower()
        matches: List[Book] = []

        for book in self._books.values():
            # Check base attributes
            if (
                q in book.title.lower()
                or q in book.author.lower()
                or q in book.genre.lower()
                or q in book.isbn.lower()
            ):
                matches.append(book)
                continue

            # Check subclass-specific fields
            if isinstance(book, FictionBook):
                if q in book.sub_genre.lower() or q in book.target_age_group.lower():
                    matches.append(book)
            elif isinstance(book, NonFictionBook):
                if q in book.subject_area.lower():
                    matches.append(book)
            elif isinstance(book, ReferenceBook):
                if q in book.edition.lower():
                    matches.append(book)

        if not matches:
            print(f"[Search Notice] No books found matching '{query}'.")
        else:
            print(f"[Search] Found {len(matches)} match(es) for '{query}':")
            for b in matches:
                status = "Available" if b.check_availability() else "Checked Out"
                print(f"  * [{b.__class__.__name__}] '{b.title}' by {b.author} (ISBN: {b.isbn}) - {status}")

        return matches

    def display_available_books(self) -> List[Book]:
        """Display and return all books currently available in the catalog.

        Returns:
            List[Book]: List of all available Book instances.
        """
        available = [book for book in self._books.values() if book.check_availability()]

        if not available:
            print("[Catalog Notice] No books are currently available in the catalog.")
            return []

        divider = "=" * 88
        print(f"\n{divider}")
        print("                           AVAILABLE BOOKS IN CATALOG")
        print(divider)
        print(f"{'ISBN':<18} | {'Title':<28} | {'Author':<20} | {'Type / Category'}")
        print("-" * 88)

        for b in available:
            # Display specialized sub-category if available
            category = b.genre
            if isinstance(b, FictionBook):
                category = f"{b.genre} ({b.sub_genre})"
            elif isinstance(b, NonFictionBook):
                category = f"{b.subject_area}"
            elif isinstance(b, ReferenceBook):
                category = f"Ref ({b.edition})"

            title_trunc = (b.title[:25] + "...") if len(b.title) > 28 else b.title
            author_trunc = (b.author[:17] + "...") if len(b.author) > 20 else b.author

            print(f"{b.isbn:<18} | {title_trunc:<28} | {author_trunc:<20} | {category}")

        print(divider)
        print(f"Total Available Books: {len(available)}\n")
        return available

    def borrow_book(self, isbn: str, raise_errors: Optional[bool] = None) -> bool:
        """Borrow a book from the catalog by its ISBN.

        Handles edge cases:
        - Book not found in the catalog
        - Book is a reference-only book (non-circulating)
        - Book is already borrowed

        Args:
            isbn (str): Unique ISBN of the book to borrow.
            raise_errors (bool, optional): Override catalog-level exception behavior.

        Returns:
            bool: True if borrowing succeeded, False otherwise.

        Raises:
            BookNotFoundError: If book doesn't exist and raising is enabled.
            ReferenceBookBorrowError: If attempting to borrow a ReferenceBook.
            BookAlreadyBorrowedError: If book is already borrowed.
        """
        clean_isbn = isbn.strip()
        book = self._books.get(clean_isbn)

        # Edge Case 1: Non-existent book
        if book is None:
            print(f"[Borrow Error] Book with ISBN '{isbn}' does not exist in the catalog.")
            if self._should_raise(raise_errors):
                raise BookNotFoundError(f"Book with ISBN '{isbn}' does not exist in catalog.")
            return False

        # Edge Case 2: ReferenceBook cannot be checked out
        if isinstance(book, ReferenceBook):
            print(
                f"[Borrow Denied] '{book.title}' (ISBN: {clean_isbn}) is a Reference Book "
                f"and cannot be checked out (Library Use Only)."
            )
            if self._should_raise(raise_errors):
                raise ReferenceBookBorrowError(
                    f"'{book.title}' is a reference-only book and cannot be borrowed."
                )
            return False

        # Edge Case 3: Already borrowed
        if not book.check_availability():
            print(
                f"[Borrow Error] Book '{book.title}' (ISBN: {clean_isbn}) is currently already borrowed."
            )
            if self._should_raise(raise_errors):
                raise BookAlreadyBorrowedError(
                    f"Book '{book.title}' (ISBN: {clean_isbn}) is already checked out."
                )
            return False

        # Update status
        success = book.update_availability(False)
        if not success:
            return False

        print(f"[Borrow Success] Successfully borrowed '{book.title}' (ISBN: {clean_isbn}).")
        if self.auto_save:
            self.save_to_json()
        return True

    def return_book(self, isbn: str, raise_errors: Optional[bool] = None) -> bool:
        """Return a borrowed book to the catalog by its ISBN.

        Handles edge cases:
        - Book not found in the catalog
        - Book was not currently borrowed

        Args:
            isbn (str): Unique ISBN of the book being returned.
            raise_errors (bool, optional): Override catalog-level exception behavior.

        Returns:
            bool: True if return succeeded, False otherwise.

        Raises:
            BookNotFoundError: If book doesn't exist and raising is enabled.
            BookNotBorrowedError: If book is already available.
        """
        clean_isbn = isbn.strip()
        book = self._books.get(clean_isbn)

        # Edge Case 1: Non-existent book
        if book is None:
            print(f"[Return Error] Book with ISBN '{isbn}' does not exist in the catalog.")
            if self._should_raise(raise_errors):
                raise BookNotFoundError(f"Book with ISBN '{isbn}' does not exist in catalog.")
            return False

        # Edge Case 2: Book was not borrowed
        if book.check_availability():
            print(
                f"[Return Notice] Book '{book.title}' (ISBN: {clean_isbn}) was not borrowed; "
                f"it is already available in the catalog."
            )
            if self._should_raise(raise_errors):
                raise BookNotBorrowedError(
                    f"Book '{book.title}' (ISBN: {clean_isbn}) is not currently borrowed."
                )
            return False

        book.update_availability(True)
        print(f"[Return Success] Successfully returned '{book.title}' (ISBN: {clean_isbn}).")

        if self.auto_save:
            self.save_to_json()
        return True

    def save_to_json(self, filepath: Optional[str] = None) -> bool:
        """Persist the catalog and all book borrowing states to a JSON file.

        Creates any missing parent directories automatically.

        Args:
            filepath (str, optional): Target file path. If None, uses self.data_filepath.

        Returns:
            bool: True if saving succeeded, False on I/O error.

        Raises:
            LibraryError: If writing fails and self.raise_errors is True.
        """
        target_path = Path(filepath) if filepath else self.data_filepath

        try:
            target_path.parent.mkdir(parents=True, exist_ok=True)
            serialized = [b.to_dict() for b in self._books.values()]

            with open(target_path, "w", encoding="utf-8") as f:
                json.dump(serialized, f, indent=4, ensure_ascii=False)

            print(f"[Persistence] Saved {len(serialized)} book(s) to '{target_path}'.")
            return True

        except (OSError, IOError) as e:
            print(f"[Persistence Error] Failed to write catalog data to '{target_path}': {e}")
            if self.raise_errors:
                raise LibraryError(f"Failed to save JSON to '{target_path}': {e}") from e
            return False

    def load_from_json(self, filepath: Optional[str] = None) -> bool:
        """Load books and borrowing states from a JSON file into memory.

        Robustly handles edge cases including non-existent files, empty files,
        and corrupted JSON syntax or invalid schema records.

        Args:
            filepath (str, optional): Source file path. If None, uses self.data_filepath.

        Returns:
            bool: True if loaded successfully, False if corrupted or unreadable.

        Raises:
            CorruptedDataError: If JSON is invalid and self.raise_errors is True.
        """
        target_path = Path(filepath) if filepath else self.data_filepath

        # Edge Case 1: File does not exist yet
        if not target_path.exists():
            print(
                f"[Persistence Notice] Storage file '{target_path}' does not exist yet. "
                f"Starting with an empty catalog."
            )
            return True

        # Edge Case 2: Empty file
        if target_path.stat().st_size == 0:
            print(
                f"[Persistence Notice] Storage file '{target_path}' is empty. "
                f"Starting with an empty catalog."
            )
            return True

        # Edge Case 3: Corrupted JSON structure or decoding error
        try:
            with open(target_path, "r", encoding="utf-8") as f:
                raw_data = json.load(f)
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            print(
                f"[Corrupted JSON Error] File '{target_path}' contains invalid or corrupted JSON: {e}. "
                f"Catalog initialized with 0 books to prevent crash."
            )
            if self.raise_errors:
                raise CorruptedDataError(
                    f"Corrupted JSON in file '{target_path}': {e}"
                ) from e
            return False

        if not isinstance(raw_data, list):
            print(
                f"[Corrupted Data Error] File '{target_path}' does not contain a JSON array. "
                f"Catalog initialized with 0 books."
            )
            if self.raise_errors:
                raise CorruptedDataError(
                    f"Expected list of books in '{target_path}', received {type(raw_data).__name__}"
                )
            return False

        loaded_books: Dict[str, Book] = {}
        for idx, item in enumerate(raw_data):
            if not isinstance(item, dict):
                print(f"[Corrupted Data Warning] Record #{idx} is not an object; skipping.")
                continue

            try:
                book = Book.from_dict(item)
                loaded_books[book.isbn] = book
            except (KeyError, TypeError, ValueError) as err:
                print(
                    f"[Corrupted Record Warning] Skipping record #{idx} due to invalid schema: {err}"
                )

        self._books = loaded_books
        print(f"[Persistence] Successfully loaded {len(self._books)} book(s) from '{target_path}'.")
        return True

    def __len__(self) -> int:
        """Return the total number of books in the catalog."""
        return len(self._books)

    def __contains__(self, isbn: str) -> bool:
        """Check if a book with the given ISBN exists in the catalog."""
        return isbn.strip() in self._books

    def __iter__(self) -> Iterator[Book]:
        """Iterate over all books in the catalog."""
        return iter(self._books.values())

    def __repr__(self) -> str:
        """Return developer-friendly string representation of the catalog."""
        return (
            f"LibraryCatalog(total_books={len(self._books)}, "
            f"storage={str(self.data_filepath)!r}, auto_save={self.auto_save})"
        )
