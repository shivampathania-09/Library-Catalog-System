"""Verification and functional test suite for the Library Catalog System.

Covers critical acceptance criteria for college submission:
1. JSON Auto-Creation: Automatic creation and pre-population of starter data if JSON is absent.
2. Method Overriding: Prevention of borrowing on ReferenceBook instances.
3. Borrow/Return State Persistence: Verification of preserved borrowing status across save/reload cycles.
"""

from __future__ import annotations

import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from main import seed_initial_data
from src.catalog import LibraryCatalog
from src.exceptions import ReferenceBookBorrowError
from src.models import Book, FictionBook, NonFictionBook, ReferenceBook


class TestLibraryCatalogSystem(unittest.TestCase):
    """Test suite covering persistence, method overriding, and auto-creation."""

    def setUp(self) -> None:
        """Create a temporary sandbox directory before each test."""
        self.test_dir = tempfile.mkdtemp()
        self.sandbox_path = Path(self.test_dir) / "test_library_data.json"

    def tearDown(self) -> None:
        """Clean up the sandbox directory after each test."""
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_json_auto_creation(self) -> None:
        """Test Case 1: JSON Auto-Creation.

        Verifies that if data/library_data.json does not exist, the system creates it
        with starter data automatically (5 sample books: 2 Fiction, 2 Non-Fiction, 1 Reference).
        """
        print("\n" + "=" * 75)
        print(" [TEST 1] Verifying JSON Auto-Creation & Starter Data Pre-population")
        print("=" * 75)

        # Ensure file does not exist initially
        self.assertFalse(self.sandbox_path.exists(), "Test JSON file should not exist prior to setup.")

        # Initialize catalog pointing to non-existent path
        catalog = LibraryCatalog(data_filepath=str(self.sandbox_path), auto_save=True)
        self.assertEqual(len(catalog), 0, "Initial catalog should be empty.")

        # Trigger seed data logic
        seeded = seed_initial_data(catalog, self.sandbox_path)

        # Assertions
        self.assertTrue(seeded, "seed_initial_data should return True when creating starter data.")
        self.assertTrue(self.sandbox_path.exists(), "data/library_data.json must be created on disk.")
        self.assertGreater(self.sandbox_path.stat().st_size, 0, "Created JSON file must not be empty.")

        # Reload from the newly created JSON file to verify valid contents
        reloaded_catalog = LibraryCatalog(data_filepath=str(self.sandbox_path), auto_save=False)
        self.assertEqual(len(reloaded_catalog), 5, "Auto-created catalog must contain exactly 5 starter books.")

        # Verify composition: 2 Fiction, 2 Non-Fiction, 1 Reference
        fiction_count = sum(1 for b in reloaded_catalog if isinstance(b, FictionBook))
        non_fiction_count = sum(1 for b in reloaded_catalog if isinstance(b, NonFictionBook))
        reference_count = sum(1 for b in reloaded_catalog if isinstance(b, ReferenceBook))

        self.assertEqual(fiction_count, 2, "Expected 2 Fiction books in starter data.")
        self.assertEqual(non_fiction_count, 2, "Expected 2 Non-Fiction books in starter data.")
        self.assertEqual(reference_count, 1, "Expected 1 Reference book in starter data.")

        print("  [PASSED] JSON file auto-created successfully with 5 pre-populated starter books.")

    def test_method_overriding_reference_book(self) -> None:
        """Test Case 2: Method Overriding.

        Verifies that attempting to borrow a ReferenceBook fails and returns a notice
        stating reference books cannot be borrowed (In-Library Use Only policy).
        """
        print("\n" + "=" * 75)
        print(" [TEST 2] Verifying Method Overriding on ReferenceBook (Borrowing Prevention)")
        print("=" * 75)

        ref_book = ReferenceBook(
            title="Encyclopedia of Computer Science",
            author="Anthony Ralston & Edwin D. Reilly",
            genre="Reference",
            isbn="978-0470842799",
            edition="4th Edition",
        )

        # Direct Model Method Overriding Verification
        # update_availability(False) must be overridden to deny borrowing and return False
        borrow_attempt_result = ref_book.update_availability(False)
        self.assertFalse(
            borrow_attempt_result,
            "ReferenceBook.update_availability(False) must return False to prevent borrowing.",
        )
        self.assertTrue(
            ref_book.check_availability(),
            "ReferenceBook availability must remain True for in-library consultation.",
        )
        self.assertTrue(
            ref_book.is_available,
            "Internal is_available attribute must remain True.",
        )

        # Catalog-Level Workflow Verification
        catalog = LibraryCatalog(data_filepath=str(self.sandbox_path), auto_save=False)
        catalog.add_book(ref_book)

        # Attempt to borrow through the catalog
        catalog_borrow_result = catalog.borrow_book(ref_book.isbn)
        self.assertFalse(
            catalog_borrow_result,
            "catalog.borrow_book() must return False when attempting to borrow a ReferenceBook.",
        )
        self.assertTrue(
            ref_book.check_availability(),
            "Book must remain available in the library after denied borrow attempt.",
        )

        # Verify custom exception raising when configured
        with self.assertRaises(ReferenceBookBorrowError):
            catalog.borrow_book(ref_book.isbn, raise_errors=True)

        print("  [PASSED] ReferenceBook correctly overrides update_availability to block borrowing.")

    def test_borrow_return_state_persistence(self) -> None:
        """Test Case 3: Borrow/Return State Persistence.

        Adds a book, borrows it, saves the state to JSON, reloads the catalog from JSON,
        and verifies that the book's status remains 'Borrowed' across restarts.
        """
        print("\n" + "=" * 75)
        print(" [TEST 3] Verifying Borrow/Return State Persistence Across Save & Reload")
        print("=" * 75)

        # 1. Initialize catalog and add a book
        catalog = LibraryCatalog(data_filepath=str(self.sandbox_path), auto_save=True)
        book = FictionBook(
            title="1984",
            author="George Orwell",
            genre="Fiction",
            isbn="978-0451524935",
            sub_genre="Dystopian",
            target_age_group="Adult",
        )
        catalog.add_book(book)
        self.assertTrue(book.check_availability(), "Book should initially be Available.")

        # 2. Borrow the book
        borrow_success = catalog.borrow_book(book.isbn)
        self.assertTrue(borrow_success, "Borrow operation should succeed.")
        self.assertFalse(book.check_availability(), "Book status must be Borrowed (False) in memory.")

        # 3. Explicitly persist to JSON
        catalog.save_to_json(str(self.sandbox_path))

        # Inspect raw JSON file to verify stored state on disk
        with open(self.sandbox_path, "r", encoding="utf-8") as f:
            raw_data = json.load(f)
        persisted_record = next(item for item in raw_data if item["isbn"] == book.isbn)
        self.assertEqual(
            persisted_record["is_available"],
            False,
            "Persisted JSON record must record 'is_available': false.",
        )

        # 4. Create an entirely new catalog instance loading from the JSON file
        new_catalog = LibraryCatalog(data_filepath=str(self.sandbox_path), auto_save=True)
        reloaded_book = new_catalog.get_book(book.isbn)

        self.assertIsNotNone(reloaded_book, "Book must exist in reloaded catalog.")
        self.assertIsInstance(reloaded_book, FictionBook, "Reloaded book must retain its concrete subclass type.")
        self.assertFalse(
            reloaded_book.check_availability(),
            "Reloaded book status MUST remain 'Borrowed' (is_available=False).",
        )
        self.assertEqual(
            reloaded_book.sub_genre,
            "Dystopian",
            "Specialized subclass attributes must be fully preserved.",
        )

        # Verify that an already borrowed reloaded book cannot be borrowed again
        second_borrow_result = new_catalog.borrow_book(book.isbn)
        self.assertFalse(
            second_borrow_result,
            "Cannot borrow an already borrowed book in the reloaded catalog.",
        )

        # 5. Return the book and verify state flips to Available and persists
        return_success = new_catalog.return_book(book.isbn)
        self.assertTrue(return_success, "Returning borrowed book should succeed.")
        self.assertTrue(reloaded_book.check_availability(), "Book should now be Available (True).")

        # 6. Reload again to verify 'Available' state persisted after return
        final_catalog = LibraryCatalog(data_filepath=str(self.sandbox_path), auto_save=False)
        final_book = final_catalog.get_book(book.isbn)
        self.assertTrue(
            final_book.check_availability(),
            "Book must persist as Available (True) after being returned.",
        )

        print("  [PASSED] Borrow and Return states successfully persisted and verified across reloads.")


def run_tests() -> bool:
    """Run the test suite with a formatted test runner.

    Returns:
        bool: True if all tests passed, False otherwise.
    """
    suite = unittest.TestLoader().loadTestsFromTestCase(TestLibraryCatalogSystem)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    if success:
        print("\n" + "#" * 75)
        print("  ALL VERIFICATION TESTS PASSED SUCCESSFULLY! (0 RUNTIME ERRORS)")
        print("#" * 75 + "\n")
    else:
        print("\n[!] Some tests failed. Please review the output above.\n")
        exit(1)
