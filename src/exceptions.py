"""Custom exception hierarchy for the Library Catalog System.

Provides clear, domain-specific exceptions for circulation errors,
missing items, invalid states, and data persistence corruption.
"""


class LibraryError(Exception):
    """Base exception for all Library Catalog System errors."""

    pass


class BookNotFoundError(LibraryError):
    """Raised when a requested book is not found in the catalog."""

    pass


class BookAlreadyBorrowedError(LibraryError):
    """Raised when attempting to borrow a book that is already checked out."""

    pass


class BookNotBorrowedError(LibraryError):
    """Raised when attempting to return a book that is not currently checked out."""

    pass


class ReferenceBookBorrowError(LibraryError):
    """Raised when attempting to borrow or check out a non-circulating reference book."""

    pass


class DuplicateBookError(LibraryError):
    """Raised when attempting to add a book with an ISBN that already exists in the catalog."""

    pass


class CorruptedDataError(LibraryError):
    """Raised when the catalog JSON file is corrupted or contains invalid data."""

    pass
