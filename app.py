"""Library Catalog System - Interactive Web Dashboard.

Run Instructions:
-----------------
To launch this interactive Streamlit web application, run the following command
in your terminal from the project root directory:

    streamlit run app.py

Optional flags:
    streamlit run app.py --server.port 8501 --server.headless true

Features:
---------
- Real-time catalog synchronization with data/library_data.json
- Executive summary KPI metric cards (Total, Available, Borrowed, Categories)
- Visual analytics: Availability donut chart & Category distribution bar chart
- Interactive catalog browser with multi-field search and filters
- Guided action forms for adding, borrowing, returning, and deleting books
- Strict validation and real-world circulation policy enforcement
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import altair as alt
import pandas as pd
import streamlit as st

from main import seed_initial_data
from src.catalog import LibraryCatalog
from src.exceptions import (
    BookAlreadyBorrowedError,
    BookNotBorrowedError,
    BookNotFoundError,
    DuplicateBookError,
    LibraryError,
    ReferenceBookBorrowError,
)
from src.models import Book, FictionBook, NonFictionBook, ReferenceBook

DATA_FILEPATH = Path("data/library_data.json")

# ==============================================================================
# Page Configuration & Custom CSS Styling
# ==============================================================================
st.set_page_config(
    page_title="Library Catalog System",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
/* Modern typography and theme enhancements */
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
}

/* Hero Header Banner */
.hero-banner {
    background: linear-gradient(135deg, #1E1B4B 0%, #312E81 50%, #4338CA 100%);
    padding: 2rem 2.5rem;
    border-radius: 16px;
    color: #FFFFFF;
    margin-bottom: 2rem;
    box-shadow: 0 10px 25px -5px rgba(30, 27, 75, 0.25);
    border: 1px solid rgba(255, 255, 255, 0.12);
}

.hero-banner h1 {
    font-size: 2.2rem;
    font-weight: 800;
    margin: 0;
    color: #FFFFFF !important;
    letter-spacing: -0.02em;
}

.hero-banner p {
    font-size: 1.05rem;
    color: #E0E7FF;
    margin: 0.5rem 0 0 0;
    font-weight: 400;
}

.hero-badges {
    display: flex;
    gap: 0.6rem;
    margin-top: 1rem;
    flex-wrap: wrap;
}

.hero-badge {
    background: rgba(255, 255, 255, 0.15);
    backdrop-filter: blur(8px);
    padding: 0.35rem 0.85rem;
    border-radius: 9999px;
    font-size: 0.8rem;
    font-weight: 600;
    letter-spacing: 0.03em;
    border: 1px solid rgba(255, 255, 255, 0.2);
    color: #FFFFFF !important;
}

/* Metric KPI Card Styling (Theme-Adaptive) */
div[data-testid="stMetric"] {
    background: var(--secondary-background-color);
    padding: 1.15rem 1.4rem;
    border-radius: 14px;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.06);
    border: 1px solid rgba(128, 128, 128, 0.18);
    transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
    overflow: visible !important;
}

div[data-testid="stMetric"]:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 22px rgba(79, 70, 229, 0.16);
    border-color: rgba(79, 70, 229, 0.35);
}

div[data-testid="stMetricLabel"] {
    font-weight: 600 !important;
}

div[data-testid="stMetricLabel"] * {
    color: var(--text-color) !important;
    opacity: 0.8 !important;
    font-size: 0.88rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.04em !important;
}

div[data-testid="stMetricValue"] {
    font-weight: 800 !important;
}

div[data-testid="stMetricValue"] * {
    color: var(--text-color) !important;
    font-size: 2.1rem !important;
}

/* Content Container Card */
.content-card {
    background: var(--secondary-background-color);
    color: var(--text-color);
    padding: 1.5rem 1.75rem;
    border-radius: 14px;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.05);
    border: 1px solid rgba(128, 128, 128, 0.16);
    margin-bottom: 1.5rem;
}

/* Status Pill Badges - Theme Adaptive */
.badge-available {
    background-color: rgba(16, 185, 129, 0.16);
    color: #10B981 !important;
    border: 1px solid rgba(16, 185, 129, 0.35);
    padding: 0.25rem 0.75rem;
    border-radius: 9999px;
    font-weight: 600;
    font-size: 0.8rem;
    display: inline-block;
}

.badge-borrowed {
    background-color: rgba(245, 158, 11, 0.16);
    color: #F59E0B !important;
    border: 1px solid rgba(245, 158, 11, 0.35);
    padding: 0.25rem 0.75rem;
    border-radius: 9999px;
    font-weight: 600;
    font-size: 0.8rem;
    display: inline-block;
}

.badge-reference {
    background-color: rgba(139, 92, 246, 0.16);
    color: #8B5CF6 !important;
    border: 1px solid rgba(139, 92, 246, 0.35);
    padding: 0.25rem 0.75rem;
    border-radius: 9999px;
    font-weight: 600;
    font-size: 0.8rem;
    display: inline-block;
}

/* Sidebar styling - Border only, preserving native theme background and text */
section[data-testid="stSidebar"] {
    border-right: 1px solid rgba(128, 128, 128, 0.15);
}

/* Primary Button Styling */
button[kind="primary"], div.stButton > button[kind="primary"], .stFormSubmitButton > button {
    background: linear-gradient(135deg, #4F46E5 0%, #4338CA 100%) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 0.55rem 1.25rem !important;
    box-shadow: 0 4px 14px rgba(79, 70, 229, 0.35) !important;
    transition: all 0.2s ease !important;
}

button[kind="primary"]:hover, div.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button:hover {
    background: linear-gradient(135deg, #4338CA 0%, #3730A3 100%) !important;
    box-shadow: 0 6px 18px rgba(79, 70, 229, 0.5) !important;
    transform: translateY(-1px) !important;
    color: #FFFFFF !important;
}

/* Secondary Button Styling */
button[kind="secondary"], div.stButton > button[kind="secondary"] {
    border-radius: 10px !important;
    font-weight: 600 !important;
    transition: all 0.2s ease !important;
}

button[kind="secondary"]:hover, div.stButton > button[kind="secondary"]:hover {
    border-color: #4F46E5 !important;
    color: #4F46E5 !important;
    transform: translateY(-1px) !important;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ==============================================================================
# Backend Synchronization & State Management
# ==============================================================================
def get_catalog() -> LibraryCatalog:
    """Retrieve and synchronize the catalog instance with the JSON persistence store.

    If the storage file does not exist or is empty, automatically pre-populates
    5 sample books using the seed data utility.

    Returns:
        LibraryCatalog: Active catalog instance synced with disk storage.
    """
    catalog = LibraryCatalog(data_filepath=str(DATA_FILEPATH), auto_save=True)
    if len(catalog) == 0:
        seed_initial_data(catalog, DATA_FILEPATH)
    return catalog


def catalog_to_dataframe(catalog: LibraryCatalog) -> pd.DataFrame:
    """Convert the catalog's in-memory book collection into a structured DataFrame.

    Args:
        catalog (LibraryCatalog): The active catalog instance.

    Returns:
        pd.DataFrame: Tabular representation of books with specialized metadata.
    """
    records: List[Dict[str, Any]] = []
    for book in catalog:
        # Determine specialized metadata and human-readable type
        book_type = book.__class__.__name__
        extra_info = "N/A"

        if isinstance(book, FictionBook):
            extra_info = f"Sub-Genre: {book.sub_genre} | Audience: {book.target_age_group}"
        elif isinstance(book, NonFictionBook):
            extra_info = f"Subject Area: {book.subject_area}"
        elif isinstance(book, ReferenceBook):
            extra_info = f"Edition: {book.edition} (Reference Only)"

        status = "Available" if book.check_availability() else "Borrowed"

        records.append(
            {
                "ISBN": book.isbn,
                "Title": book.title,
                "Author": book.author,
                "Category / Type": book_type.replace("Book", " Book"),
                "Genre": book.genre,
                "Status": status,
                "Specialized Details": extra_info,
            }
        )

    if not records:
        return pd.DataFrame(
            columns=[
                "ISBN",
                "Title",
                "Author",
                "Category / Type",
                "Genre",
                "Status",
                "Specialized Details",
            ]
        )

    df = pd.DataFrame(records)
    return df


# ==============================================================================
# Header & KPI Metrics Section
# ==============================================================================
def render_header(catalog: LibraryCatalog) -> None:
    """Render the top hero header banner and primary summary KPI cards.

    Args:
        catalog (LibraryCatalog): The active catalog instance.
    """
    st.markdown(
        """
        <div class="hero-banner">
            <h1>📚 Library Catalog Management System</h1>
            <p>Interactive MCA Python Project Dashboard • Object-Oriented Architecture with JSON Persistence</p>
            <div class="hero-badges">
                <span class="hero-badge">🟢 Real-Time Sync</span>
                <span class="hero-badge">🔒 OOP Encapsulation</span>
                <span class="hero-badge">⚡ Auto-Saved to JSON</span>
                <span class="hero-badge">🎓 MCA Semester 1</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Calculate Summary Metrics
    total_books = len(catalog)
    available_books = sum(1 for b in catalog if b.check_availability())
    borrowed_books = total_books - available_books

    # Distinct categories/genres
    genres = {b.genre for b in catalog}
    types = {b.__class__.__name__ for b in catalog}
    distinct_categories = len(genres.union(types))

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(
            label="Total Books",
            value=total_books,
            delta="In Collection",
            delta_color="off",
        )
    with col2:
        st.metric(
            label="Available Books",
            value=available_books,
            delta=f"{(available_books / total_books * 100):.0f}% ready" if total_books else "0%",
            delta_color="normal",
        )
    with col3:
        st.metric(
            label="Borrowed Books",
            value=borrowed_books,
            delta=f"{borrowed_books} checked out",
            delta_color="inverse" if borrowed_books > 0 else "off",
        )
    with col4:
        st.metric(
            label="Distinct Genres / Types",
            value=distinct_categories,
            delta="Classified",
            delta_color="off",
        )

    st.markdown("<div style='margin-bottom: 1.5rem;'></div>", unsafe_allow_html=True)


# ==============================================================================
# Tab 1: Dashboard Overview (Analytics & Charts)
# ==============================================================================
def render_dashboard_overview(catalog: LibraryCatalog) -> None:
    """Render the visual analytics dashboard with charts and circulation summary.

    Args:
        catalog (LibraryCatalog): The active catalog instance.
    """
    st.subheader("📊 Collection Analytics & Status")

    total_books = len(catalog)
    if total_books == 0:
        st.info("The catalog is currently empty. Add books or reset sample data.")
        return

    available_count = sum(1 for b in catalog if b.check_availability())
    borrowed_count = total_books - available_count

    chart_col1, chart_col2 = st.columns(2)

    # Chart 1: Availability Status Donut Chart (Altair Theme-Adaptive)
    with chart_col1:
        st.markdown("##### 🍩 Availability Breakdown")
        status_items = []
        if available_count > 0:
            status_items.append(
                {"Status": f"Available ({available_count})", "Count": available_count, "Key": "Available"}
            )
        if borrowed_count > 0:
            status_items.append(
                {"Status": f"Borrowed ({borrowed_count})", "Count": borrowed_count, "Key": "Borrowed"}
            )

        if status_items:
            donut_df = pd.DataFrame(status_items)
            donut_chart = (
                alt.Chart(donut_df)
                .mark_arc(innerRadius=62, outerRadius=105, cornerRadius=4)
                .encode(
                    theta=alt.Theta(field="Count", type="quantitative"),
                    color=alt.Color(
                        field="Key",
                        type="nominal",
                        scale=alt.Scale(
                            domain=["Available", "Borrowed"],
                            range=["#10B981", "#F59E0B"],
                        ),
                        legend=alt.Legend(
                            title=None,
                            orient="bottom",
                            labelFontSize=12,
                            direction="horizontal",
                        ),
                    ),
                    tooltip=[
                        alt.Tooltip("Status:N", title="Circulation"),
                        alt.Tooltip("Count:Q", title="Books Count"),
                    ],
                )
                .properties(height=260)
            )
            st.altair_chart(donut_chart, use_container_width=True)
        else:
            st.info("No circulation data to visualize.")

    # Chart 2: Book Distribution by Type (Streamlit Native Bar Chart)
    with chart_col2:
        st.markdown("##### 📈 Distribution by Book Type")
        type_counts: Dict[str, int] = {
            "Fiction": sum(1 for b in catalog if isinstance(b, FictionBook)),
            "Non-Fiction": sum(1 for b in catalog if isinstance(b, NonFictionBook)),
            "Reference": sum(1 for b in catalog if isinstance(b, ReferenceBook)),
            "Standard": sum(
                1
                for b in catalog
                if not isinstance(b, (FictionBook, NonFictionBook, ReferenceBook))
            ),
        }
        # Filter out zero categories for clean plotting
        type_df = pd.DataFrame(
            [{"Book Type": k, "Count": v} for k, v in type_counts.items() if v > 0]
        ).set_index("Book Type")

        st.bar_chart(type_df, y="Count", color="#4F46E5", use_container_width=True)

    # Secondary Breakdown by Genre
    st.markdown("##### 🏷️ Book Distribution Across Literary Genres")
    genre_series = pd.Series([b.genre for b in catalog]).value_counts()
    genre_df = pd.DataFrame({"Genre": genre_series.index, "Books": genre_series.values}).set_index(
        "Genre"
    )
    st.bar_chart(genre_df, y="Books", color="#6366F1", use_container_width=True)

    # Quick Summary Cards
    st.markdown("---")
    st.markdown("##### ⚡ Collection Highlights")
    hl_col1, hl_col2, hl_col3 = st.columns(3)

    with hl_col1:
        ref_count = sum(1 for b in catalog if isinstance(b, ReferenceBook))
        st.info(f"🏛️ **{ref_count} Reference Materials** protected under in-library consultation policy.")

    with hl_col2:
        fict_count = sum(1 for b in catalog if isinstance(b, FictionBook))
        st.success(f"📖 **{fict_count} Fiction Titles** across multiple reading age demographics.")

    with hl_col3:
        nonfict_count = sum(1 for b in catalog if isinstance(b, NonFictionBook))
        st.warning(f"🔬 **{nonfict_count} Non-Fiction Resources** cataloged in academic fields.")


# ==============================================================================
# Tab 2: Catalog Browser & Search
# ==============================================================================
def render_catalog_browser(catalog: LibraryCatalog) -> None:
    """Render the interactive book catalog with keyword search and filtering.

    Args:
        catalog (LibraryCatalog): The active catalog instance.
    """
    st.subheader("🔍 Catalog Inventory Browser")

    df = catalog_to_dataframe(catalog)
    if df.empty:
        st.info("No books found in the catalog.")
        return

    # Filter Controls
    search_col, status_col, type_col = st.columns([2.5, 1, 1])

    with search_col:
        search_query = st.text_input(
            "Search Books",
            placeholder="Search by Title, Author, ISBN, Genre, or Subject...",
            label_visibility="collapsed",
        ).strip().lower()

    with status_col:
        status_filter = st.selectbox(
            "Filter by Status",
            options=["All Statuses", "Available", "Borrowed"],
            label_visibility="collapsed",
        )

    with type_col:
        type_options = ["All Types"] + sorted(list(df["Category / Type"].unique()))
        type_filter = st.selectbox(
            "Filter by Category",
            options=type_options,
            label_visibility="collapsed",
        )

    # Apply Filters
    filtered_df = df.copy()

    if search_query:
        mask = (
            filtered_df["Title"].str.lower().str.contains(search_query)
            | filtered_df["Author"].str.lower().str.contains(search_query)
            | filtered_df["ISBN"].str.lower().str.contains(search_query)
            | filtered_df["Genre"].str.lower().str.contains(search_query)
            | filtered_df["Specialized Details"].str.lower().str.contains(search_query)
        )
        filtered_df = filtered_df[mask]

    if status_filter != "All Statuses":
        filtered_df = filtered_df[filtered_df["Status"] == status_filter]

    if type_filter != "All Types":
        filtered_df = filtered_df[filtered_df["Category / Type"] == type_filter]

    st.caption(f"Showing **{len(filtered_df)}** of **{len(df)}** books")

    # Render Interactive Data Table
    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "ISBN": st.column_config.TextColumn("ISBN", width="medium"),
            "Title": st.column_config.TextColumn("Title", width="large"),
            "Author": st.column_config.TextColumn("Author", width="medium"),
            "Category / Type": st.column_config.TextColumn("Category", width="small"),
            "Genre": st.column_config.TextColumn("Genre", width="small"),
            "Status": st.column_config.TextColumn("Availability", width="small"),
            "Specialized Details": st.column_config.TextColumn("Specialized Attributes", width="large"),
        },
    )

    # Optional Raw JSON View
    with st.expander("📄 View Raw Persistence JSON"):
        if DATA_FILEPATH.exists():
            with open(DATA_FILEPATH, "r", encoding="utf-8") as f:
                st.code(f.read(), language="json")


# ==============================================================================
# Tab 3: Manage Books (Add / Delete)
# ==============================================================================
def render_manage_books(catalog: LibraryCatalog) -> None:
    """Render forms for adding new books and removing existing books.

    Args:
        catalog (LibraryCatalog): The active catalog instance.
    """
    st.subheader("🛠️ Catalog Management")

    add_tab, delete_tab = st.tabs(["➕ Add New Book", "🗑️ Remove Book"])

    # Sub-Tab 1: Add New Book
    with add_tab:
        st.markdown("#### Register a New Book into the Catalog")

        with st.form("add_book_form", clear_on_submit=True):
            category_choice = st.selectbox(
                "Select Book Category",
                options=[
                    "Fiction Book (Sub-Genre & Target Age Group)",
                    "Non-Fiction Book (Academic / Subject Area)",
                    "Reference Book (In-Library Consultation Only, Edition)",
                    "Standard Book (General Collection)",
                ],
            )

            col1, col2 = st.columns(2)
            with col1:
                title = st.text_input("Title *", placeholder="e.g. To Kill a Mockingbird")
                author = st.text_input("Author *", placeholder="e.g. Harper Lee")

            with col2:
                isbn = st.text_input("ISBN (Unique Identifier) *", placeholder="e.g. 978-0061120084")
                genre = st.text_input("Genre *", placeholder="e.g. Classic, Sci-Fi, History")

            # Conditional category fields
            sub_genre = ""
            target_age = ""
            subject_area = ""
            edition = ""

            if "Fiction" in category_choice and "Non-Fiction" not in category_choice:
                c_sub, c_age = st.columns(2)
                with c_sub:
                    sub_genre = st.text_input("Sub-Genre *", placeholder="e.g. Southern Gothic, Dystopian")
                with c_age:
                    target_age = st.text_input("Target Age Group *", placeholder="e.g. Young Adult, Adult")

            elif "Non-Fiction" in category_choice:
                subject_area = st.text_input(
                    "Academic Subject Area *",
                    placeholder="e.g. Sociology, Quantum Physics, World History",
                )

            elif "Reference" in category_choice:
                st.info(
                    "ℹ️ **Circulation Rule**: Reference books are designated for in-library use only "
                    "and cannot be borrowed."
                )
                edition = st.text_input("Edition / Revision *", placeholder="e.g. 5th Edition (Revised 2024)")

            submit_add = st.form_submit_button("➕ Add Book to Catalog", use_container_width=True)

            if submit_add:
                # Validation checks
                if not title.strip() or not author.strip() or not isbn.strip():
                    st.error("Please fill in all required fields (Title, Author, ISBN).")
                elif isbn.strip() in catalog:
                    existing = catalog.get_book(isbn.strip())
                    st.error(
                        f"Cannot add book: A book with ISBN '{isbn.strip()}' already exists "
                        f"('{existing.title}' by {existing.author})."
                    )
                else:
                    new_book: Book
                    clean_genre = genre.strip() or "General"

                    if "Fiction" in category_choice and "Non-Fiction" not in category_choice:
                        new_book = FictionBook(
                            title=title.strip(),
                            author=author.strip(),
                            genre=clean_genre,
                            isbn=isbn.strip(),
                            sub_genre=sub_genre.strip() or "General Fiction",
                            target_age_group=target_age.strip() or "General Audience",
                        )
                    elif "Non-Fiction" in category_choice:
                        new_book = NonFictionBook(
                            title=title.strip(),
                            author=author.strip(),
                            genre=clean_genre,
                            isbn=isbn.strip(),
                            subject_area=subject_area.strip() or "General Studies",
                        )
                    elif "Reference" in category_choice:
                        new_book = ReferenceBook(
                            title=title.strip(),
                            author=author.strip(),
                            genre=clean_genre,
                            isbn=isbn.strip(),
                            edition=edition.strip() or "Standard Edition",
                        )
                    else:
                        new_book = Book(
                            title=title.strip(),
                            author=author.strip(),
                            genre=clean_genre,
                            isbn=isbn.strip(),
                        )

                    success = catalog.add_book(new_book)
                    if success:
                        st.success(f"🎉 Successfully added '{new_book.title}' (ISBN: {new_book.isbn}) to the catalog!")
                        st.rerun()
                    else:
                        st.error("Failed to add book due to an unexpected catalog error.")

    # Sub-Tab 2: Delete Book
    with delete_tab:
        st.markdown("#### Remove a Book from the Catalog")

        if len(catalog) == 0:
            st.info("The catalog is currently empty.")
        else:
            book_options = {
                f"{b.title} — {b.isbn} ({b.author})": b.isbn
                for b in catalog
            }

            selected_label = st.selectbox("Select Book to Remove", options=list(book_options.keys()))
            selected_isbn = book_options[selected_label]
            target_book = catalog.get_book(selected_isbn)

            if target_book:
                st.warning(
                    f"⚠️ You are about to permanently delete **'{target_book.title}'** "
                    f"by {target_book.author} (ISBN: `{target_book.isbn}`)."
                )

                confirm_delete = st.checkbox("I confirm that I want to remove this book from the catalog.")
                if st.button("🗑️ Confirm & Delete Book", type="primary", disabled=not confirm_delete):
                    success = catalog.remove_book(selected_isbn)
                    if success:
                        st.success(f"Successfully removed '{target_book.title}' from storage.")
                        st.rerun()
                    else:
                        st.error("Failed to remove book from catalog.")


# ==============================================================================
# Tab 4: Borrow & Return Circulation
# ==============================================================================
def render_circulation(catalog: LibraryCatalog) -> None:
    """Render interactive borrowing and return workflows with policy validation.

    Args:
        catalog (LibraryCatalog): The active catalog instance.
    """
    st.subheader("🔄 Circulation Desk (Borrow & Return)")

    borrow_col, return_col = st.columns(2)

    # 1. Borrow Book Section
    with borrow_col:
        st.markdown("#### 📤 Check Out / Borrow a Book")
        st.caption("Select an available book from the collection to borrow.")

        available_books = [b for b in catalog if b.check_availability()]

        if not available_books:
            st.warning("No books are currently available for borrowing.")
        else:
            borrow_options = {
                f"{b.title} ({b.isbn}) [{b.__class__.__name__.replace('Book', '')}]": b.isbn
                for b in available_books
            }

            selected_borrow_label = st.selectbox(
                "Choose Book to Borrow",
                options=list(borrow_options.keys()),
                key="borrow_select",
            )
            borrow_isbn = borrow_options[selected_borrow_label]
            target_borrow_book = catalog.get_book(borrow_isbn)

            if isinstance(target_borrow_book, ReferenceBook):
                st.error(
                    "🚫 **Notice**: This is a Reference Book and cannot be checked out "
                    "(Library Consultation Only)."
                )
                st.button("Borrow Selected Book", disabled=True, key="borrow_disabled_btn")
            else:
                if st.button("📤 Borrow Selected Book", type="primary", key="borrow_btn"):
                    success = catalog.borrow_book(borrow_isbn)
                    if success:
                        st.success(
                            f"🎉 Successfully checked out **'{target_borrow_book.title}'**! "
                            "Please return on time."
                        )
                        st.rerun()
                    else:
                        st.error("Borrowing could not be completed.")

    # 2. Return Book Section
    with return_col:
        st.markdown("#### 📥 Check In / Return a Book")
        st.caption("Return a currently borrowed book back to available status.")

        borrowed_books = [b for b in catalog if not b.check_availability()]

        if not borrowed_books:
            st.success("✅ All circulating books are currently present in the library! No outstanding checkouts.")
        else:
            return_options = {
                f"{b.title} ({b.isbn}) — {b.author}": b.isbn
                for b in borrowed_books
            }

            selected_return_label = st.selectbox(
                "Choose Borrowed Book to Return",
                options=list(return_options.keys()),
                key="return_select",
            )
            return_isbn = return_options[selected_return_label]
            target_return_book = catalog.get_book(return_isbn)

            if st.button("📥 Return Selected Book", type="primary", key="return_btn"):
                success = catalog.return_book(return_isbn)
                if success:
                    st.success(f"✅ Successfully checked in **'{target_return_book.title}'**! Now available on shelf.")
                    st.rerun()
                else:
                    st.error("Return could not be processed.")


# ==============================================================================
# Sidebar & Main Execution Flow
# ==============================================================================
def main() -> None:
    """Main application routine initializing catalog and routing active view."""
    catalog = get_catalog()

    # Sidebar Brand & Navigation
    with st.sidebar:
        st.markdown("### 🏛️ Library Navigator")
        st.markdown("Select a module to view or manage:")

        selected_page = st.radio(
            "Navigation",
            options=[
                "📊 Dashboard Overview",
                "🔍 Catalog Browser",
                "🛠️ Manage Books (Add/Delete)",
                "🔄 Borrow / Return",
            ],
            index=0,
            label_visibility="collapsed",
        )

        st.markdown("---")
        st.markdown("##### 📌 System Summary")
        st.write(f"• **Storage File**: `{DATA_FILEPATH}`")
        st.write(f"• **Total Titles**: `{len(catalog)}`")
        st.write(f"• **Available**: `{sum(1 for b in catalog if b.check_availability())}`")
        st.write(f"• **Borrowed**: `{sum(1 for b in catalog if not b.check_availability())}`")

        st.markdown("---")
        if st.button("🔄 Reset Sample Seed Data", use_container_width=True):
            # Clear catalog and re-seed
            catalog._books.clear()
            seed_initial_data(catalog, DATA_FILEPATH)
            st.success("Reset catalog to 5 sample books!")
            st.rerun()

        st.caption("College MCA Project • Python OOP & Streamlit")

    # Render Header Banner & KPI Cards
    render_header(catalog)

    # Route to the Selected Section
    if selected_page == "📊 Dashboard Overview":
        render_dashboard_overview(catalog)
    elif selected_page == "🔍 Catalog Browser":
        render_catalog_browser(catalog)
    elif selected_page == "🛠️ Manage Books (Add/Delete)":
        render_manage_books(catalog)
    elif selected_page == "🔄 Borrow / Return":
        render_circulation(catalog)


if __name__ == "__main__":
    main()
