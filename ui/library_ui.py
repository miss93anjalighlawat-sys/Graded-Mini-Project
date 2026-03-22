# -----------------------------------------------
# Part A - Library System UI
# -----------------------------------------------

import streamlit as st
import sys, os
import pandas as pd
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from part_a.library import (
    books, members, borrow_log,
    add_book, register_member,
    borrow_book, return_book,
    search_books, show_available_books_by_genre,
    show_members_who_issued_books, most_popular_genre
)

def show():
    st.title("📖 City Library Management System")
    st.markdown("---")

    # --- Tabs for each feature ---
    tab1, tab2, tab3, tab4 = st.tabs([
        "📚 Books", "👥 Members", "🔄 Borrow / Return", "📊 Reports"
    ])

    # ── Tab 1: Books ──────────────────────────────
    with tab1:
        st.subheader("Add a New Book")
        with st.form("add_book_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                book_id = st.text_input("Book ID", placeholder="e.g. B001")
                title = st.text_input("Title", placeholder="e.g. Atomic Habits")
            with col2:
                author = st.text_input("Author", placeholder="e.g. James Clear")
                genre = st.selectbox("Genre", [
                    "Fiction", "Science", "History",
                    "Technology", "Self Help", "Psychology"
                ])
            add_book_clicked = st.form_submit_button("Add Book", use_container_width=True)

        if add_book_clicked:
            if book_id and title and author:
                results = add_book(book_id, title, author, genre)
                if results["success"]:
                    st.success(results["message"])
                    new_book = results["data"]
                    st.caption(f"Added {new_book['title']} to the {new_book['genre']} section.")
                else:
                    st.error(results["message"])
            else:
                st.error("Please fill in all fields")

        st.markdown("---")
        st.subheader("All Books in Library")
        if books:
            df_books = pd.DataFrame(books.values())
            st.dataframe(df_books, use_container_width=True)
        else:
            st.info("No books added yet")

    # ── Tab 2: Members ────────────────────────────
    with tab2:
        st.subheader("Register a New Member")
        with st.form("register_member_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                mid = st.text_input("Member ID", placeholder="e.g. M001")
                name = st.text_input("Name", placeholder="e.g. Rahul Sharma")
            with col2:
                age = st.number_input("Age", min_value=5, max_value=100, value=20)
                contact = st.text_input("Contact", placeholder="e.g. rahul@email.com")
            register_clicked = st.form_submit_button("Register Member", use_container_width=True)

        if register_clicked:
            if mid and name and contact:
                results = register_member(mid, name, int(age), contact)
                if results["success"]:
                    st.success(results["message"])
                else:
                    st.error(results["message"])
            else:
                st.error("Please fill in all fields")

        st.markdown("---")
        st.subheader("All Members")
        if members:
            df_mem = pd.DataFrame([
                {
                    "ID": member_id,
                    "Name": member["name"],
                    "Age": member["age"],
                    "Contact": member["contact"],
                    "Books Borrowed": len(member["issued_books"])
                }
                for member_id, member in members.items()
            ])
            st.dataframe(df_mem, use_container_width=True)
        else:
            st.info("No members registered yet")

    # ── Tab 3: Borrow / Return ────────────────────
    with tab3:
        st.subheader("Borrow / Return a Book")
        with st.form("borrow_return_form", clear_on_submit=True):
            action_col1, action_col2 = st.columns(2)
            with action_col1:
                member_id = st.text_input("Member ID", placeholder="e.g. M001", key="borrow_return_member_id")
            with action_col2:
                book_id = st.text_input("Book ID", placeholder="e.g. B001", key="borrow_return_book_id")

            button_col1, button_col2 = st.columns(2)
            borrow_clicked = button_col1.form_submit_button("Borrow", use_container_width=True)
            return_clicked = button_col2.form_submit_button("Return", use_container_width=True)

        if borrow_clicked or return_clicked:
            if not member_id or not book_id:
                st.error("Fill in both fields")
            else:
                result = borrow_book(member_id, book_id) if borrow_clicked else return_book(member_id, book_id)
                if result["success"]:
                    st.success(result["message"])
                else:
                    st.error(result["message"])

        st.markdown("---")
        st.subheader("Borrow / Return Log")
        if borrow_log:
            st.dataframe(pd.DataFrame(borrow_log), use_container_width=True)
        else:
            st.info("No transactions yet")

    # ── Tab 4: Reports ────────────────────────────
    with tab4:
        # ── Search ────────────────────────────────────
        st.subheader("🔍 Search Books")
        with st.form("search_books_form", clear_on_submit=True):
            keyword = st.text_input("Enter title or author name")
            search_clicked = st.form_submit_button("🔍 Search", use_container_width=True)

        if search_clicked:
            if not keyword:
                st.warning("Type something to search")
            else:
                result = search_books(keyword)
                if result["success"]:
                    st.success(result["message"])
                    st.dataframe(
                        pd.DataFrame(result["data"]),
                        use_container_width=True,
                        hide_index=True
                    )
                else:
                    st.warning(result["message"])

        st.markdown("---")

        # ── Genre Filter ──────────────────────────────
        st.subheader("📚 Available Books by Genre")
        genre_pick = st.selectbox("Select a genre", [
            "Fiction", "Science", "History",
            "Technology", "Self Help", "Psychology"
        ])

        if st.button("🔎 Show Available Books", use_container_width=True):
            result = show_available_books_by_genre(genre_pick)
            if result["success"]:
                st.success(result["message"])
                st.dataframe(
                    pd.DataFrame(result["data"]),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.warning(result["message"])

        st.markdown("---")

        # ── Members who issued books ───────────────────
        st.subheader("👥 Members with Active Loans")

        if st.button("📋 Show Active Members", use_container_width=True):
            result = show_members_who_issued_books()
            if result["success"]:
                st.success(result["message"])
                rows = [
                    {
                        "Member ID"  : m["member_id"],
                        "Member Name": m["name"],
                        "Age"        : m["age"],
                        "Contact"    : m["contact"],
                        "Books Held" : ", ".join(m["issued_books"])
                    }
                    for m in result["data"]
                ]
                st.dataframe(
                    pd.DataFrame(rows),
                    use_container_width=True,
                    hide_index=True
                )
            else:
                st.info(result["message"])

        st.markdown("---")

        # ── Most Popular Genre ─────────────────────────
        st.subheader("📊 Most Popular Genre")

        if st.button("🏆 Show Genre Popularity", use_container_width=True):
            result = most_popular_genre()
            if result["success"]:
                st.success(result["message"])
                genre_count = result["data"]
                df_genre = pd.DataFrame(
                    genre_count.items(),
                    columns=["Genre", "Times Borrowed"]
                ).sort_values("Times Borrowed", ascending=False)

                # styled table
                st.dataframe(
                    df_genre.style.background_gradient(
                        cmap="Greens", subset=["Times Borrowed"]
                    ),
                    use_container_width=True,
                    hide_index=True
                )
                # bar chart
                st.bar_chart(df_genre.set_index("Genre"))
            else:
                st.info(result["message"])