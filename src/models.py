"""Domain models for the Library Catalog System.

This module defines the core Book hierarchy:
- Book: Base class representing general book items in the library catalog.
- FictionBook: Subclass representing fictional works with sub-genre and audience metadata.
- NonFictionBook: Subclass representing factual and academic works categorized by subject area.
- ReferenceBook: Subclass representing non-circulating reference materials with edition tracking.
"""

from typing import Any, Dict, Optional


class Book:
    """Represents a standard book in the library catalog.

    Attributes:
        title (str): Title of the book.
        author (str): Author or creator of the book.
        genre (str): General genre or category of the book.
        isbn (str): International Standard Book Number (unique identifier).
        is_available (bool): Current availability status (True if available, False if borrowed).
    """

    def __init__(
        self,
        title: str,
        author: str,
        genre: str,
        isbn: str,
        is_available: bool = True,
    ) -> None:
        """Initialize a new Book instance.

        Args:
            title (str): Title of the book.
            author (str): Author of the book.
            genre (str): Genre classification of the book.
            isbn (str): Unique 10- or 13-digit ISBN string.
            is_available (bool, optional): Initial availability status. Defaults to True.
        """
        self.title: str = title
        self.author: str = author
        self.genre: str = genre
        self.isbn: str = isbn
        self.is_available: bool = is_available

    def check_availability(self) -> bool:
        """Check whether the book is currently available in the catalog.

        Returns:
            bool: True if the book is available for borrowing or consultation, False otherwise.
        """
        return self.is_available

    def update_availability(self, status: bool) -> bool:
        """Update the circulation availability status of the book.

        Args:
            status (bool): The new availability status (True = available, False = checked out).

        Returns:
            bool: True indicating the availability status was successfully updated.
        """
        self.is_available = status
        return True

    def display_details(self) -> str:
        """Display formatted details of the book.

        Prints the information to the standard console and returns the formatted text.

        Returns:
            str: Human-readable string representation of the book details.
        """
        status_text = "Available" if self.is_available else "Checked Out / Unavailable"
        details = (
            f"--- Book Details ---\n"
            f"Title        : {self.title}\n"
            f"Author       : {self.author}\n"
            f"Genre        : {self.genre}\n"
            f"ISBN         : {self.isbn}\n"
            f"Availability : {status_text}"
        )
        print(details)
        return details

    def __str__(self) -> str:
        """Return a user-friendly string representation of the book."""
        status_text = "Available" if self.is_available else "Checked Out"
        return f"'{self.title}' by {self.author} [{self.genre}] (ISBN: {self.isbn}) - {status_text}"

    def __repr__(self) -> str:
        """Return a developer-friendly, unambiguous representation of the book."""
        return (
            f"{self.__class__.__name__}(title={self.title!r}, author={self.author!r}, "
            f"genre={self.genre!r}, isbn={self.isbn!r}, is_available={self.is_available!r})"
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize the Book instance to a dictionary for JSON persistence.

        Returns:
            dict[str, Any]: Dictionary containing book data and type identifier.
        """
        return {
            "type": self.__class__.__name__,
            "title": self.title,
            "author": self.author,
            "genre": self.genre,
            "isbn": self.isbn,
            "is_available": self.is_available,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Book":
        """Deserialize a dictionary to a Book or appropriate specialized subclass.

        Args:
            data (dict[str, Any]): Dictionary containing serialized book data.

        Returns:
            Book: An instance of Book, FictionBook, NonFictionBook, or ReferenceBook.

        Raises:
            KeyError: If required fields are missing from the data dictionary.
        """
        book_type = data.get("type", "Book")
        if book_type == "FictionBook":
            return FictionBook(
                title=data["title"],
                author=data["author"],
                genre=data.get("genre", "Fiction"),
                isbn=data["isbn"],
                sub_genre=data.get("sub_genre", ""),
                target_age_group=data.get("target_age_group", ""),
                is_available=data.get("is_available", True),
            )
        elif book_type == "NonFictionBook":
            return NonFictionBook(
                title=data["title"],
                author=data["author"],
                genre=data.get("genre", "Non-Fiction"),
                isbn=data["isbn"],
                subject_area=data.get("subject_area", ""),
                is_available=data.get("is_available", True),
            )
        elif book_type == "ReferenceBook":
            return ReferenceBook(
                title=data["title"],
                author=data["author"],
                genre=data.get("genre", "Reference"),
                isbn=data["isbn"],
                edition=data.get("edition", ""),
                is_available=data.get("is_available", True),
            )
        else:
            return Book(
                title=data["title"],
                author=data["author"],
                genre=data.get("genre", "General"),
                isbn=data["isbn"],
                is_available=data.get("is_available", True),
            )


class FictionBook(Book):
    """Represents a fictional book in the library catalog.

    Inherits from Book and includes specialized fiction attributes:
    sub_genre and target_age_group.

    Attributes:
        sub_genre (str): Specific literary sub-category (e.g., 'Fantasy', 'Dystopian', 'Mystery').
        target_age_group (str): Intended reader demographic (e.g., 'Children', 'Young Adult', 'Adult').
    """

    def __init__(
        self,
        title: str,
        author: str,
        genre: str = "Fiction",
        isbn: str = "",
        sub_genre: str = "",
        target_age_group: str = "",
        is_available: bool = True,
    ) -> None:
        """Initialize a new FictionBook instance.

        Supports both standard signature `(title, author, genre, isbn, sub_genre, target_age_group)`
        and simplified signature omitting `genre`: `(title, author, isbn, sub_genre, target_age_group)`.

        Args:
            title (str): Title of the book.
            author (str): Author of the book.
            genre (str, optional): Main genre. Defaults to "Fiction".
            isbn (str, optional): Unique ISBN string.
            sub_genre (str, optional): Specific sub-genre (e.g., 'High Fantasy', 'Sci-Fi').
            target_age_group (str, optional): Target readership (e.g., 'Young Adult', 'Adult').
            is_available (bool, optional): Availability status. Defaults to True.
        """
        # Accommodate callers providing 5 positional args without explicit genre
        if target_age_group == "" and sub_genre != "":
            target_age_group = sub_genre
            sub_genre = isbn
            isbn = genre
            genre = "Fiction"

        super().__init__(
            title=title,
            author=author,
            genre=genre,
            isbn=isbn,
            is_available=is_available,
        )
        self.sub_genre: str = sub_genre
        self.target_age_group: str = target_age_group

    def display_details(self) -> str:
        """Display formatted details of the fiction book including specialized fields.

        Prints details to standard output and returns the formatted text.

        Returns:
            str: Human-readable string representation of the fiction book details.
        """
        status_text = "Available" if self.is_available else "Checked Out / Unavailable"
        details = (
            f"--- Fiction Book Details ---\n"
            f"Title            : {self.title}\n"
            f"Author           : {self.author}\n"
            f"Genre            : {self.genre}\n"
            f"ISBN             : {self.isbn}\n"
            f"Availability     : {status_text}\n"
            f"Sub-Genre        : {self.sub_genre}\n"
            f"Target Age Group : {self.target_age_group}"
        )
        print(details)
        return details

    def __repr__(self) -> str:
        """Return a developer-friendly representation of the fiction book."""
        return (
            f"{self.__class__.__name__}(title={self.title!r}, author={self.author!r}, "
            f"genre={self.genre!r}, isbn={self.isbn!r}, sub_genre={self.sub_genre!r}, "
            f"target_age_group={self.target_age_group!r}, is_available={self.is_available!r})"
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize the FictionBook instance to a dictionary for JSON persistence."""
        data = super().to_dict()
        data["sub_genre"] = self.sub_genre
        data["target_age_group"] = self.target_age_group
        return data


class NonFictionBook(Book):
    """Represents a non-fiction work in the library catalog.

    Inherits from Book and includes a specialized subject_area attribute.

    Attributes:
        subject_area (str): Academic or domain field (e.g., 'Science', 'History', 'Philosophy').
    """

    def __init__(
        self,
        title: str,
        author: str,
        genre: str = "Non-Fiction",
        isbn: str = "",
        subject_area: str = "",
        is_available: bool = True,
    ) -> None:
        """Initialize a new NonFictionBook instance.

        Supports both standard signature `(title, author, genre, isbn, subject_area)`
        and simplified signature omitting `genre`: `(title, author, isbn, subject_area)`.

        Args:
            title (str): Title of the book.
            author (str): Author of the book.
            genre (str, optional): Main genre. Defaults to "Non-Fiction".
            isbn (str, optional): Unique ISBN string.
            subject_area (str, optional): Academic or research subject area.
            is_available (bool, optional): Availability status. Defaults to True.
        """
        # Accommodate callers providing 4 positional args without explicit genre
        if subject_area == "" and isbn != "":
            subject_area = isbn
            isbn = genre
            genre = "Non-Fiction"

        super().__init__(
            title=title,
            author=author,
            genre=genre,
            isbn=isbn,
            is_available=is_available,
        )
        self.subject_area: str = subject_area

    def display_details(self) -> str:
        """Display formatted details of the non-fiction book including subject area.

        Prints details to standard output and returns the formatted text.

        Returns:
            str: Human-readable string representation of the non-fiction book details.
        """
        status_text = "Available" if self.is_available else "Checked Out / Unavailable"
        details = (
            f"--- Non-Fiction Book Details ---\n"
            f"Title        : {self.title}\n"
            f"Author       : {self.author}\n"
            f"Genre        : {self.genre}\n"
            f"ISBN         : {self.isbn}\n"
            f"Availability : {status_text}\n"
            f"Subject Area : {self.subject_area}"
        )
        print(details)
        return details

    def __repr__(self) -> str:
        """Return a developer-friendly representation of the non-fiction book."""
        return (
            f"{self.__class__.__name__}(title={self.title!r}, author={self.author!r}, "
            f"genre={self.genre!r}, isbn={self.isbn!r}, subject_area={self.subject_area!r}, "
            f"is_available={self.is_available!r})"
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize the NonFictionBook instance to a dictionary for JSON persistence."""
        data = super().to_dict()
        data["subject_area"] = self.subject_area
        return data


class ReferenceBook(Book):
    """Represents a reference-only book in the library catalog.

    Reference books are strictly non-circulating and designated for in-library
    use only. Borrowing attempts are blocked via the overridden update_availability method.

    Attributes:
        edition (str): Specific edition or revision (e.g., '11th Edition', 'Revised 2024').
    """

    def __init__(
        self,
        title: str,
        author: str,
        genre: str = "Reference",
        isbn: str = "",
        edition: str = "",
        is_available: bool = True,
    ) -> None:
        """Initialize a new ReferenceBook instance.

        Supports both standard signature `(title, author, genre, isbn, edition)`
        and simplified signature omitting `genre`: `(title, author, isbn, edition)`.

        Args:
            title (str): Title of the reference material.
            author (str): Author or editorial board.
            genre (str, optional): Main genre. Defaults to "Reference".
            isbn (str, optional): Unique ISBN string.
            edition (str, optional): Edition details (e.g., '3rd Edition').
            is_available (bool, optional): Availability status. Defaults to True.
        """
        # Accommodate callers providing 4 positional args without explicit genre
        if edition == "" and isbn != "":
            edition = isbn
            isbn = genre
            genre = "Reference"

        super().__init__(
            title=title,
            author=author,
            genre=genre,
            isbn=isbn,
            is_available=True,  # Reference books remain available in-library
        )
        self.edition: str = edition

    def update_availability(self, status: bool) -> bool:
        """Override update_availability to prevent borrowing reference-only books.

        Reference materials are non-circulating and must remain inside the library at all times.
        Any attempt to mark the book as unavailable (borrowed) is rejected.

        Args:
            status (bool): The requested availability status.

        Returns:
            bool: False if an attempt is made to borrow (status=False), indicating rejection.
                  True if setting availability to True (in-library availability).
        """
        if not status:
            print(
                f"[Circulation Notice] Action Denied: '{self.title}' is a reference-only book "
                f"and cannot be checked out or borrowed."
            )
            return False
        self.is_available = True
        return True

    def display_details(self) -> str:
        """Display formatted details of the reference book including edition and policy.

        Prints details to standard output and returns the formatted text.

        Returns:
            str: Human-readable string representation of the reference book details.
        """
        details = (
            f"--- Reference Book Details (In-Library Use Only) ---\n"
            f"Title        : {self.title}\n"
            f"Author       : {self.author}\n"
            f"Genre        : {self.genre}\n"
            f"ISBN         : {self.isbn}\n"
            f"Availability : Available (In-Library Reference Only)\n"
            f"Edition      : {self.edition}\n"
            f"Circulation  : Non-Circulating / Cannot be Borrowed"
        )
        print(details)
        return details

    def __repr__(self) -> str:
        """Return a developer-friendly representation of the reference book."""
        return (
            f"{self.__class__.__name__}(title={self.title!r}, author={self.author!r}, "
            f"genre={self.genre!r}, isbn={self.isbn!r}, edition={self.edition!r}, "
            f"is_available={self.is_available!r})"
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize the ReferenceBook instance to a dictionary for JSON persistence."""
        data = super().to_dict()
        data["edition"] = self.edition
        return data

