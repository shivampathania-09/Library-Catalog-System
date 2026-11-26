"""Library Catalog System package.

This package provides core domain models, catalog management, and custom
exceptions for managing books, fiction titles, non-fiction resources, and
reference materials with JSON persistence.
"""

from .catalog import LibraryCatalog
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

__all__ = [
    "Book",
    "FictionBook",
    "NonFictionBook",
    "ReferenceBook",
    "LibraryCatalog",
    "LibraryError",
    "BookNotFoundError",
    "BookAlreadyBorrowedError",
    "BookNotBorrowedError",
    "ReferenceBookBorrowError",
    "DuplicateBookError",
    "CorruptedDataError",
]
