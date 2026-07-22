"""
📚 LIBRARY INVENTORY SYSTEM - Python Edition
============================================
This is like a digital librarian that helps you:
- Keep track of all books in the library
- Know how many copies of each book we have
- Find where each book is located
- Add new books
- Remove old books
- Search for books
- Check books in and out

Think of it like a magical bookshelf that remembers everything!
"""

import json
import os
from datetime import datetime, timedelta

class Book:
    """
    This is like a 'book card' that holds all information about one book.
    Just like how you might have a card for each book in a real library!
    """
    def __init__(self, title, author, isbn, location, copies=1):
        self.title = title              # Name of the book (like "Harry Potter")
        self.author = author            # Who wrote the book
        self.isbn = isbn                # Special ID number for the book
        self.location = location        # Where to find it (like "Shelf A3")
        self.copies = copies            # How many copies we have
        self.available_copies = copies  # How many are available to borrow
        self.borrowed_copies = 0        # How many are currently borrowed
        self.borrowers = {}             # Who borrowed which copy
        
    def to_dict(self):
        """Convert book info to a dictionary (like writing it on a card)"""
        return {
            'title': self.title,
            'author': self.author,
            'isbn': self.isbn,
            'location': self.location,
            'copies': self.copies,
            'available_copies': self.available_copies,
            'borrowed_copies': self.borrowed_copies,
            'borrowers': self.borrowers
        }
    
    @classmethod
    def from_dict(cls, data):
        """Create a Book object from dictionary data"""
        book = cls(
            data['title'],
            data['author'],
            data['isbn'],
            data['location'],
            data['copies']
        )
        book.available_copies = data['available_copies']
        book.borrowed_copies = data['borrowed_copies']
        book.borrowers = data.get('borrowers', {})
        return book

class Library:
    """
    This is the main library system - like the big bookshelf that holds all books!
    It knows everything about every book in the library.
    """
    def __init__(self):
        self.books = []  # This is like our list of all book cards
        self.load_data()  # Try to load saved books from computer memory
        
    def add_book(self, title, author, isbn, location, copies=1):
        """
        Adding a new book to the library!
        Like putting a new book on the shelf for the first time.
        """
        # Check if we already have this book (by ISBN)
        for book in self.books:
            if book.isbn == isbn:
                # If we already have it, just add more copies
                book.copies += copies
                book.available_copies += copies
                print(f"✅ Added {copies} more copy(ies) of '{title}'!")
                self.save_data()
                return
        
        # If it's a new book, create a new card for it
        new_book = Book(title, author, isbn, location, copies)
        self.books.append(new_book)
        print(f"✅ New book '{title}' added to the library!")
        self.save_data()
    
    def remove_book(self, isbn):
        """
        Removing a book from the library.
        Like taking a book off the shelf forever.
        """
        for i, book in enumerate(self.books):
            if book.isbn == isbn:
                # Ask if they're sure (we don't want to accidentally lose books!)
                confirm = input(f"Are you sure you want to remove '{book.title}'? (yes/no): ")
                if confirm.lower() == 'yes':
                    # If all copies are available, we can remove it
                    if book.available_copies == book.copies:
                        self.books.pop(i)
                        print(f"🗑️ Book '{book.title}' removed from library!")
                        self.save_data()
                        return
                    else:
                        print(f"❌ Cannot remove - {book.borrowed_copies} copy(ies) are currently borrowed!")
                        print("Please collect all copies first.")
                        return
                else:
                    print("📚 Removal cancelled.")
                    return
        
        print(f"❌ No book found with ISBN: {isbn}")
    
    def search_books(self, query):
        """
        Searching for books! Like asking the librarian "Do you have this book?"
        You can search by title, author, or ISBN.
        """
        query = query.lower().strip()
        results = []
        
        for book in self.books:
            # Check if the search matches title, author, or ISBN
            if (query in book.title.lower() or 
                query in book.author.lower() or 
                query in book.isbn.lower()):
                results.append(book)
        
        if results:
            print(f"\n🔍 Found {len(results)} book(s) matching '{query}':")
            print("=" * 70)
            for book in results:
                self.display_book_info(book)
        else:
            print(f"❌ No books found matching '{query}'")
        
        return results
    
    def display_book_info(self, book):
        """
        Show all information about a book in a nice, organized way.
        Like reading the book's card!
        """
        print(f"\n📖 Title: {book.title}")
        print(f"✍️  Author: {book.author}")
        print(f"🔢 ISBN: {book.isbn}")
        print(f"📍 Location: {book.location}")
        print(f"📚 Total copies: {book.copies}")
        print(f"✅ Available copies: {book.available_copies}")
        print(f"🔴 Borrowed copies: {book.borrowed_copies}")
        
        # Show who borrowed which copy
        if book.borrowers:
            print("👤 Borrowers:")
            for copy_num, borrower in book.borrowers.items():
                print(f"   - Copy #{copy_num}: {borrower}")
        print("-" * 70)
    
    def borrow_book(self, isbn, borrower_name):
        """
        Borrowing a book! Like taking a book home to read.
        We need to know which book (by ISBN) and who is borrowing it.
        """
        for book in self.books:
            if book.isbn == isbn:
                if book.available_copies > 0:
                    # Find the next available copy number
                    copy_num = book.copies - book.available_copies + 1
                    
                    # Mark the book as borrowed
                    book.available_copies -= 1
                    book.borrowed_copies += 1
                    book.borrowers[str(copy_num)] = borrower_name
                    
                    print(f"✅ '{book.title}' borrowed successfully by {borrower_name}!")
                    print(f"📅 Please return it within 14 days.")
                    self.save_data()
                    return
                else:
                    print(f"❌ Sorry, all copies of '{book.title}' are currently borrowed!")
                    return
        
        print(f"❌ No book found with ISBN: {isbn}")
    
    def return_book(self, isbn, borrower_name):
        """
        Returning a book! Like bringing the book back to the library.
        """
        for book in self.books:
            if book.isbn == isbn:
                # Find which copy this person borrowed
                found_copy = None
                for copy_num, borrower in book.borrowers.items():
                    if borrower.lower() == borrower_name.lower():
                        found_copy = copy_num
                        break
                
                if found_copy:
                    # Return the book
                    book.available_copies += 1
                    book.borrowed_copies -= 1
                    del book.borrowers[found_copy]
                    
                    print(f"✅ '{book.title}' returned successfully by {borrower_name}!")
                    self.save_data()
                    return
                else:
                    print(f"❌ {borrower_name} hasn't borrowed '{book.title}'")
                    return
        
        print(f"❌ No book found with ISBN: {isbn}")
    
    def display_all_books(self):
        """
        Show all books in the library! Like walking through the whole library.
        """
        if not self.books:
            print("\n📭 The library is empty! Add some books first.")
            return
        
        print("\n" + "=" * 80)
        print("📚 COMPLETE LIBRARY INVENTORY")
        print("=" * 80)
        
        # Show total statistics
        total_books = sum(book.copies for book in self.books)
        total_available = sum(book.available_copies for book in self.books)
        total_borrowed = sum(book.borrowed_copies for book in self.books)
        
        print(f"📊 Total books: {total_books}")
        print(f"✅ Available: {total_available}")
        print(f"🔴 Borrowed: {total_borrowed}")
        print("=" * 80)
        
        for i, book in enumerate(self.books, 1):
            print(f"\n{i}. {book.title}")
            print(f"   Author: {book.author}")
            print(f"   Location: {book.location}")
            print(f"   Copies: {book.copies} (Available: {book.available_copies}, Borrowed: {book.borrowed_copies})")
            if book.borrowers:
                print("   Borrowed by:")
                for copy_num, borrower in book.borrowers.items():
                    print(f"     - Copy #{copy_num}: {borrower}")
    
    def save_data(self):
        """
        Save the library data to a file! Like writing everything down in a book.
        This way we don't lose our data when we close the program.
        """
        data = []
        for book in self.books:
            data.append(book.to_dict())
        
        with open('library_data.json', 'w') as f:
            json.dump(data, f, indent=2)
    
    def load_data(self):
        """
        Load library data from a file! Like reading our notes from before.
        """
        if os.path.exists('library_data.json'):
            try:
                with open('library_data.json', 'r') as f:
                    data = json.load(f)
                    self.books = [Book.from_dict(book_data) for book_data in data]
                print("📖 Loaded saved library data!")
            except:
                print("⚠️  Couldn't load data, starting fresh.")
                self.books = []
    
    def get_location(self, isbn):
        """
        Find where a book is located! Like using a map of the library.
        """
        for book in self.books:
            if book.isbn == isbn:
                print(f"📍 '{book.title}' is located at: {book.location}")
                return book.location
        
        print(f"❌ No book found with ISBN: {isbn}")
        return None

def main():
    """
    This is the main program - like the librarian's desk!
    It shows the menu and handles what the user wants to do.
    """
    library = Library()
    
    print("\n" + "🎉" * 20)
    print("📚 WELCOME TO THE LIBRARY INVENTORY SYSTEM! 📚")
    print("🎉" * 20)
    print("\nImagine you're a librarian, and you need to keep track of all the books!")
    
    while True:
        print("\n" + "=" * 50)
        print("WHAT WOULD YOU LIKE TO DO?")
        print("=" * 50)
        print("1. 📖 Add a new book")
        print("2. 🗑️ Remove a book")
        print("3. 🔍 Search for a book")
        print("4. 📚 Show all books")
        print("5. 👤 Borrow a book")
        print("6. ↩️ Return a book")
        print("7. 📍 Find book location")
        print("8. 💾 Save and exit")
        print("=" * 50)
        
        choice = input("\nEnter your choice (1-8): ").strip()
        
        if choice == '1':
            print("\n📖 ADD A NEW BOOK")
            print("-" * 30)
            title = input("Book title: ").strip()
            author = input("Author name: ").strip()
            isbn = input("ISBN number: ").strip()
            location = input("Location (e.g., Shelf A3, Section B): ").strip()
            
            try:
                copies = int(input("Number of copies: "))
                if copies <= 0:
                    print("❌ Number of copies must be positive!")
                    continue
            except ValueError:
                print("❌ Please enter a valid number!")
                continue
            
            library.add_book(title, author, isbn, location, copies)
        
        elif choice == '2':
            print("\n🗑️ REMOVE A BOOK")
            print("-" * 30)
            isbn = input("Enter the ISBN of the book to remove: ").strip()
            library.remove_book(isbn)
        
        elif choice == '3':
            print("\n🔍 SEARCH FOR A BOOK")
            print("-" * 30)
            query = input("Search by title, author, or ISBN: ").strip()
            library.search_books(query)
        
        elif choice == '4':
            library.display_all_books()
        
        elif choice == '5':
            print("\n👤 BORROW A BOOK")
            print("-" * 30)
            isbn = input("Enter the ISBN of the book: ").strip()
            borrower = input("Enter your name: ").strip()
            if borrower:
                library.borrow_book(isbn, borrower)
            else:
                print("❌ Please enter a valid name!")
        
        elif choice == '6':
            print("\n↩️ RETURN A BOOK")
            print("-" * 30)
            isbn = input("Enter the ISBN of the book: ").strip()
            borrower = input("Enter your name: ").strip()
            if borrower:
                library.return_book(isbn, borrower)
            else:
                print("❌ Please enter a valid name!")
        
        elif choice == '7':
            print("\n📍 FIND BOOK LOCATION")
            print("-" * 30)
            isbn = input("Enter the ISBN of the book: ").strip()
            library.get_location(isbn)
        
        elif choice == '8':
            print("\n💾 Saving library data...")
            library.save_data()
            print("👋 Goodbye! See you next time!")
            break
        
        else:
            print("❌ Invalid choice! Please enter a number between 1 and 8.")

if __name__ == "__main__":
    main()
