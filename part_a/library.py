#------------------------------------------------------
# City Library Management System
# Part A: Library Class -IIT Madras Pravartk Mini Project
# Author: Anjali Singh
#------------------------------------------------------

from datetime import datetime

#----Data Stores for Books and Members-----------------------
books = {} # book_id: {title, author, available_copies}
members = {} # member_id: {name, issued_books}
borrow_log = [] # List of {member_id, book_id, borrow_date, return_date}

#---- Add a new book to the library
def add_book(book_id, title, author, genre):
    """Adds a new book to the library collection."""
    if book_id in books:
        return {"success": False, "message": f"Book ID {book_id} already exists.", "data": None}
        
    books[book_id] = {
        'title': title,
        'author': author,
        'genre': genre,
        'status': 'Available'
    }
    return {"success": True, "message":f"Book '{title}' added successfully by {author}.", "data": books[book_id]}

#---- Register a new member
def register_member(member_id, name, age, contact):
    """Registers a new member to the library."""
    if member_id in members:
        return {"success": False, "message": f"Member ID {member_id} already exists.", "data": None}
    members[member_id] = {
        'name': name,
        'age': age,
        'contact': contact,
        'issued_books': [] # List of book_ids this member has issued
    }
    return {"success": True, "message":f"Member '{name}' registered successfully.", "data": members[member_id]}

#---- Borrow a book
def borrow_book(member_id, book_id):
    """Allows a member to borrow a book if it's available."""
    # Check if member exists 
    if member_id not in members:
        return {"success": False, "message":f"Error: Member ID {member_id} not found.", "data": None}
        
    # Check if member has already issued 5 books for now I am not enforcing this limit, but it can be easily added back if needed
    #if len(members[member_id]['issued_books']) >= 5:
    #    return {"success": False, "message":"Error: {members[member_id]['name']} has already issued 5 books."}
    # 
    if book_id not in books:
        return {"success": False, "message": f"Error: Book ID {book_id} not found.", "data": None}

    if books[book_id]['status'] == 'Issued':
        return {"success": False, "message": f"Sorry, '{books[book_id]['title']}' is currently unavailable.", "data": None}
    
    
    # Update book status and member's issued books
    books[book_id]['status'] = 'Issued'
    members[member_id]['issued_books'].append(book_id)
    
    # Log the borrowing action
    borrow_log.append({
        'action': 'Borrow',
        'member': members[member_id]['name'],
        'book': books[book_id]['title'],
        'genre': books[book_id]['genre'],
        'time': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'borrow_date': datetime.now(),
        'return_date': None
    })
    
    return {"success": True, "message": f"'{books[book_id]['title']}' has been issued to {members[member_id]['name']} successfully.", "data": books[book_id]}

#---- Return a book
def return_book(member_id, book_id):
    """Allows a member to return a book they have borrowed."""
    if member_id not in members:
        return {"success": False, "message": f"Error: Member ID {member_id} not found.", "data": None}

    if book_id not in books:
        return {"success": False, "message": f"Error: Book ID {book_id} not found.", "data": None}
    # Check if the member has actually issued this book
    if book_id not in members[member_id]['issued_books']:
        return {"success": False, "message": f"Error: '{books[book_id]['title']}' was not issued by {members[member_id]['name']}.", "data": None}
    
    # Update book status and member's issued books
    books[book_id]['status'] = 'Available'
    members[member_id]['issued_books'].remove(book_id)
    
    # Update return_date on the matching borrow record
    matched = False
    for log in reversed(borrow_log):
        if (
            log['action'] == 'Borrow'
            and log['member'] == members[member_id]['name']
            and log['book'] == books[book_id]['title']
            and log['return_date'] is None
        ):
            log['return_date'] = datetime.now()
            matched = True
            break

    if not matched:
        return {"success": False, "message": f"Warning: could not find open borrow record for {members[member_id]['name']} / {books[book_id]['title']}", "data": None}

    return {"success": True, "message": f"'{books[book_id]['title']}' has been returned by {members[member_id]['name']} successfully.", "data": books[book_id]}

# show available books in a genre
def show_available_books_by_genre(genre):
    """Displays all available books in the specified genre."""
    found = [
        {"book_id": book_id, **details}
        for book_id, details in books.items()
        if details['genre'].lower() == genre.lower() and details['status'] == 'Available'
    ]
    if found:
        return {"success": True, "message": f"Found {len(found)} available book(s) in genre '{genre}'.", "data": found}
    return {"success": False, "message": f"No available books found in genre '{genre}'.", "data": []}

# show members who issued books
def show_members_who_issued_books():
    """Displays all members who currently have issued books."""
    active = []
    for member_id, details in members.items():
        if details['issued_books']:
            titles = [books[bid]['title'] for bid in details['issued_books'] if bid in books]
            active.append({
                "member_id": member_id,
                "name": details['name'],
                "age": details['age'],
                "contact": details['contact'],
                "issued_books": titles
            })
    if active:
        return {"success": True, "message": f"{len(active)} member(s) currently have active loans.", "data": active}
    return {"success": False, "message": "No active issuances right now.", "data": []}

# search for a book by title or author
def search_books(query):
    """Searches for books by title or author matching the query."""
    results = [
        {"book_id": book_id, **details}
        for book_id, details in books.items()
        if query.lower() in details['title'].lower() or query.lower() in details['author'].lower()
    ]
    if results:
        return {"success": True, "message": f"Found {len(results)} book(s) matching '{query}'.", "data": results}
    return {"success": False, "message": f"No books found matching '{query}'.", "data": []}

# most popular genre
def most_popular_genre():
    """Analyzes the borrow log to determine the most popular genre based on borrow counts."""
    genre_count = {}
    for log in borrow_log:
        if log['action'] == 'Borrow':
            genre = log['genre']
            genre_count[genre] = genre_count.get(genre, 0) + 1
    if not genre_count:
        return {"success": False, "message": "No borrow records found to determine popular genre.", "data": {}}
    popular_genre = max(genre_count, key=genre_count.get)
    return {
        "success": True,
        "message": f"The most popular genre is '{popular_genre}' with {genre_count[popular_genre]} borrow(s).",
        "data": genre_count
    }

# -----------------------------------------------
# Seed Data - pre-loads sample data into the
# in-memory stores so the UI starts with real data
# -----------------------------------------------
def seed_data():
    """Loads sample books, members and transactions 
    into memory so the UI has data to show on startup."""

    # only seed if stores are empty - avoids duplicates on rerun
    if books or members:
        return
    #Adding some books
    print("\n--- Adding Books ---")
    add_book("B001", "The Great Gatsby", "F. Scott Fitzgerald", "Fiction")
    add_book("B002", "To Kill a Mockingbird", "Harper Lee", "Fiction")
    add_book("B003", "A Brief History of Time", "Stephen Hawking", "Science")
    add_book("B004", "The Art of Computer Programming", "Donald Knuth", "Computer Science")
    add_book("B005", "The Lord of the Rings", "J.R.R. Tolkien", "Fantasy")
    print("\n--- Registering Members ---")
    register_member("M001", "Alice Johnson", 30,"alice@example.com")
    register_member("M002", "Bob Smith", 25,"bob@example.com")
    register_member("M003", "Charlie Brown", 35,"charlie@example.com")
    print("\n--- Borrowing Books ---")
    borrow_book("M001", "B001")
    borrow_book("M001", "B002")
    borrow_book("M002", "B003")
    borrow_book("M003", "B004")
    borrow_book("M003", "B005")
    print("\n--- Returning Books ---")
    return_book("M001", "B001")
    return_book("M002", "B003")
    print("\n--- Available Books in Fiction ---")
    show_available_books_by_genre("Fiction")
    print("\n--- Members Who Issued Books ---")
    show_members_who_issued_books()
    print("\n--- Search for 'Time' ---")
    search_books("Time")
    print("\n--- Most Popular Genre ---")
    most_popular_genre()
    add_book("B001", "The Great Gatsby", "F. Scott Fitzgerald", "Fiction")
    register_member("M001", "Alice", 28, "alice@example.com")
    borrow_book("M001", "B001")
    return_book("M001", "B001")
    most_popular_genre()

    #---------------------------------------------------------------------
    #Test Run
    #----------------------------------------------------------------------
    
if __name__ == "__main__":
    seed_data()
    print({"success": True, "message":"Library seeded with {len(books)} books." , "data": {"books": books, "members": members, "borrow_log": borrow_log}})

    
    


