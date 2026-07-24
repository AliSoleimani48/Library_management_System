from MyLibrary.Library import Library
from GUI.GUIstup import GUIstup


def menu():
    lib = Library()

    while True:
        print("\n1. Add book")
        print("2. Remove book (by ID)")
        print("3. Search book (by title)")
        print("4. Show all books")
        print("5. Borrow book (by ID)")
        print("6. Return book (by ID)")
        print("7. Sort books")
        print("8. Filter books")
        print("9. Search by author")
        print("10. Search by genre")
        print("11. Edit book (by ID)")
        print("12. Total books")
        print("13. Borrowed books count")
        print("14. Available books count")
        print("15. Save library")
        print("16. Load library")
        print("17. Show available book titles")
        print("18. Show overdue books")
        print("19. Launch GUI")
        print("0. Exit")

        choice = input("Choose: ")

        if choice == "1":
            title = input("Title: ")
            author = input("Author: ")
            about = input("About: ")
            genre = input("Genre: ")
            isbn = input("ISBN (optional, Enter to skip): ")
            lib.add_book(title, author, about, genre, isbn)

        elif choice == "2":
            book_id = input("Book ID to remove: ")
            if book_id.isdigit():
                lib.remove_book(int(book_id))
            else:
                print("ID must be a number.")

        elif choice == "3":
            title = input("Title to search: ")
            lib.show_books(lib.search_book(title))

        elif choice == "4":
            lib.show_books()

        elif choice == "5":
            book_id = input("Book ID to borrow: ")
            member = input("Member name: ")
            if book_id.isdigit():
                result = lib.borrow_book(int(book_id), member)
                if result == "ok":
                    print("Book borrowed.")
                elif result == "not_found":
                    print("Book not found.")
                elif result == "already_borrowed":
                    print("Book is already borrowed.")
                elif result == "invalid_member":
                    print("Member name is required.")
            else:
                print("ID must be a number.")

        elif choice == "6":
            book_id = input("Book ID to return: ")
            if book_id.isdigit():
                status, fee = lib.return_book(int(book_id))
                if status == "ok":
                    if fee > 0:
                        print(f"Book returned. Late fee: {fee}")
                    else:
                        print("Book returned. No late fee.")
                elif status == "not_found":
                    print("Book not found.")
                elif status == "not_borrowed":
                    print("Book was not borrowed.")
            else:
                print("ID must be a number.")

        elif choice == "7":
            key = input("Sort by (title/author/genre/status/id): ").strip().lower()
            lib.show_books(lib.sort_books(key))

        elif choice == "8":
            status = input("Filter by (available/borrowed/all): ").strip().lower()
            lib.show_books(lib.filter_books(status))

        elif choice == "9":
            author = input("Author name: ")
            lib.show_books(lib.search_by_author(author))

        elif choice == "10":
            genre = input("Genre: ")
            lib.show_books(lib.search_by_genre(genre))

        elif choice == "11":
            book_id = input("Book ID to edit: ")
            if not book_id.isdigit():
                print("ID must be a number.")
                continue
            print("Leave a field empty to keep it unchanged.")
            new_title = input("New title: ").strip() or None
            new_author = input("New author: ").strip() or None
            new_about = input("New about: ").strip() or None
            new_genre = input("New genre: ").strip() or None
            new_isbn = input("New ISBN: ").strip() or None
            lib.edit_book(int(book_id), new_title, new_author, new_about, new_genre, new_isbn)

        elif choice == "12":
            lib.total_books()

        elif choice == "13":
            lib.borrowed_books()

        elif choice == "14":
            lib.available_books()

        elif choice == "15":
            filename = input("Filename to save (Enter for default 'library.json'): ").strip()
            lib.save(filename) if filename else lib.save()

        elif choice == "16":
            filename = input("Filename to load (Enter for default 'library.json'): ").strip()
            lib.load(filename) if filename else lib.load()

        elif choice == "17":
            lib.show_available()

        elif choice == "18":
            overdue = lib.overdue_books()
            if not overdue:
                print("No overdue books.")
            else:
                lib.show_books(overdue)

        elif choice == "19":
            GUIstup()

        elif choice == "0":
            break

        else:
            print("Invalid choice")


if __name__ == "__main__":
    menu()