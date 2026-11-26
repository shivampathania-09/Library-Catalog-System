"""Comprehensive tests for LibraryCatalog and edge cases."""

import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from src.catalog import LibraryCatalog
from src.exceptions import (
    BookAlreadyBorrowedError,
    BookNotBorrowedError,
    BookNotFoundError,
    CorruptedDataError,
    DuplicateBookError,
    ReferenceBookBorrowError,
)
from src.models import Book, FictionBook, NonFictionBook, ReferenceBook


class TestLibraryCatalog(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.json_path = os.path.join(self.test_dir, "test_data.json")
        self.catalog = LibraryCatalog(data_filepath=self.json_path, auto_save=False)

        self.book1 = FictionBook("Dune", "Frank Herbert", "Sci-Fi", "978-0441013593", "Space Opera", "Adult")
        self.book2 = NonFictionBook("Sapiens", "Yuval Noah Harari", "History", "978-0062316097", "Anthropology")
        self.book3 = ReferenceBook("Encyclopedia", "Various", "Reference", "978-1593392925", "15th Edition")

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_add_and_duplicate(self):
        self.assertTrue(self.catalog.add_book(self.book1))
        self.assertEqual(len(self.catalog), 1)
        # Duplicate test
        self.assertFalse(self.catalog.add_book(self.book1))
        with self.assertRaises(DuplicateBookError):
            self.catalog.add_book(self.book1, raise_errors=True)

    def test_remove_book(self):
        self.catalog.add_book(self.book1)
        self.assertTrue(self.catalog.remove_book(self.book1.isbn))
        self.assertEqual(len(self.catalog), 0)
        # Non-existent book removal
        self.assertFalse(self.catalog.remove_book("000-0000000000"))
        with self.assertRaises(BookNotFoundError):
            self.catalog.remove_book("000-0000000000", raise_errors=True)

    def test_search_books(self):
        self.catalog.add_book(self.book1)
        self.catalog.add_book(self.book2)
        self.catalog.add_book(self.book3)

        # Title search
        matches = self.catalog.search_books("Dune")
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0].title, "Dune")

        # Author search
        matches = self.catalog.search_books("Harari")
        self.assertEqual(len(matches), 1)

        # Subclass field search (sub_genre)
        matches = self.catalog.search_books("Space Opera")
        self.assertEqual(len(matches), 1)

        # Subject area search
        matches = self.catalog.search_books("Anthropology")
        self.assertEqual(len(matches), 1)

        # Non-existent query edge case
        matches = self.catalog.search_books("Quantum Mechanics 999")
        self.assertEqual(len(matches), 0)

        # Empty query edge case
        self.assertEqual(self.catalog.search_books("   "), [])

    def test_display_available_books(self):
        self.catalog.add_book(self.book1)
        self.catalog.add_book(self.book2)
        avail = self.catalog.display_available_books()
        self.assertEqual(len(avail), 2)

    def test_borrow_and_return_cycle(self):
        self.catalog.add_book(self.book1)
        self.assertTrue(self.catalog.borrow_book(self.book1.isbn))
        self.assertFalse(self.book1.check_availability())

        # Edge case: already borrowed
        self.assertFalse(self.catalog.borrow_book(self.book1.isbn))
        with self.assertRaises(BookAlreadyBorrowedError):
            self.catalog.borrow_book(self.book1.isbn, raise_errors=True)

        # Successful return
        self.assertTrue(self.catalog.return_book(self.book1.isbn))
        self.assertTrue(self.book1.check_availability())

        # Edge case: return book that wasn't borrowed
        self.assertFalse(self.catalog.return_book(self.book1.isbn))
        with self.assertRaises(BookNotBorrowedError):
            self.catalog.return_book(self.book1.isbn, raise_errors=True)

    def test_borrow_non_existent_book(self):
        self.assertFalse(self.catalog.borrow_book("999-9999999999"))
        with self.assertRaises(BookNotFoundError):
            self.catalog.borrow_book("999-9999999999", raise_errors=True)

    def test_borrow_reference_book(self):
        self.catalog.add_book(self.book3)
        self.assertFalse(self.catalog.borrow_book(self.book3.isbn))
        with self.assertRaises(ReferenceBookBorrowError):
            self.catalog.borrow_book(self.book3.isbn, raise_errors=True)
        # Should remain available for in-library use
        self.assertTrue(self.book3.check_availability())

    def test_json_persistence(self):
        self.catalog.add_book(self.book1)
        self.catalog.add_book(self.book2)
        self.catalog.add_book(self.book3)
        self.catalog.borrow_book(self.book1.isbn)  # Dune borrowed

        # Save to JSON
        self.assertTrue(self.catalog.save_to_json(self.json_path))

        # Create new catalog and load from JSON
        new_catalog = LibraryCatalog(data_filepath=self.json_path, auto_save=False)
        self.assertEqual(len(new_catalog), 3)

        dune = new_catalog.get_book(self.book1.isbn)
        self.assertIsInstance(dune, FictionBook)
        self.assertFalse(dune.check_availability())  # Preserved borrowed state
        self.assertEqual(dune.sub_genre, "Space Opera")

        sapiens = new_catalog.get_book(self.book2.isbn)
        self.assertIsInstance(sapiens, NonFictionBook)
        self.assertEqual(sapiens.subject_area, "Anthropology")

        ref = new_catalog.get_book(self.book3.isbn)
        self.assertIsInstance(ref, ReferenceBook)
        self.assertEqual(ref.edition, "15th Edition")
        # Subclass behavior preserved
        self.assertFalse(new_catalog.borrow_book(ref.isbn))

    def test_corrupted_json_handling(self):
        # Write corrupted JSON
        with open(self.json_path, "w", encoding="utf-8") as f:
            f.write("{ invalid json corrupted content }")

        corrupt_catalog = LibraryCatalog(data_filepath=self.json_path, raise_errors=False)
        self.assertEqual(len(corrupt_catalog), 0)

        with self.assertRaises(CorruptedDataError):
            LibraryCatalog(data_filepath=self.json_path, raise_errors=True)

    def test_corrupted_schema_handling(self):
        # Write valid JSON array with corrupted object schema
        with open(self.json_path, "w", encoding="utf-8") as f:
            json.dump([{"missing_fields": 123}, "not a dict"], f)

        catalog = LibraryCatalog(data_filepath=self.json_path, raise_errors=False)
        self.assertEqual(len(catalog), 0)


if __name__ == "__main__":
    unittest.main()
