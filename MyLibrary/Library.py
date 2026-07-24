import json
from datetime import date, timedelta


# ===== ISBN validation helpers =====

def _isbn10_valid(isbn):
    if len(isbn) != 10 or not isbn[:9].isdigit():
        return False
    if not (isbn[9].isdigit() or isbn[9].upper() == "X"):
        return False

    total = 0
    for i, ch in enumerate(isbn):
        value = 10 if ch.upper() == "X" else int(ch)
        total += (10 - i) * value

    return total % 11 == 0


def _isbn13_valid(isbn):
    if len(isbn) != 13 or not isbn.isdigit():
        return False

    total = 0
    for i, ch in enumerate(isbn):
        weight = 1 if i % 2 == 0 else 3
        total += weight * int(ch)

    return total % 10 == 0


def validate_isbn(isbn):
    """ISBN-10 یا ISBN-13 رو با checksum واقعی اعتبارسنجی می‌کنه."""
    cleaned = isbn.replace("-", "").replace(" ", "")
    if len(cleaned) == 10:
        return _isbn10_valid(cleaned)
    elif len(cleaned) == 13:
        return _isbn13_valid(cleaned)
    return False


# ===== Library =====

class Library:
    LATE_FEE_PER_DAY = 500   # جریمه دیرکرد به ازای هر روز (واحد دلخواه، مثلا تومان)
    DEFAULT_LOAN_DAYS = 14   # مدت پیش‌فرض امانت به روز

    def __init__(self):
        self.books = []
        self._next_id = 1

    def _generate_id(self):
        new_id = self._next_id
        self._next_id += 1
        return new_id

    def _find_by_id(self, book_id):
        for book in self.books:
            if book["id"] == book_id:
                return book
        return None

    # ----- CRUD -----

    def add_book(self, title, author, about, genre, isbn=""):
        isbn = isbn.strip()
        if isbn and not validate_isbn(isbn):
            print(f'Invalid ISBN: "{isbn}".')
            return None

        book = {
            "id": self._generate_id(),
            "isbn": isbn,
            "title": title,
            "author": author,
            "about": about,
            "genre": genre,
            "status": "available",
            "borrowed_by": None,
            "borrow_date": None,
            "due_date": None,
        }
        self.books.append(book)
        print(f'Book "{title}" added with ID {book["id"]}.')
        return book["id"]

    def remove_book(self, book_id):
        book = self._find_by_id(book_id)
        if not book:
            print("Book not found.")
            return False
        self.books.remove(book)
        print(f'Book "{book["title"]}" (ID {book_id}) removed.')
        return True

    def search_book(self, title):
        """جستجوی متنی روی عنوان؛ چون عنوان‌ها می‌تونن تکراری باشن، لیست برمی‌گردونه."""
        query = title.strip().lower()
        results = [b for b in self.books if query in b["title"].lower()]
        if not results:
            print("Book not found.")
        return results

    def show_books(self, books=None):
        books_to_show = books if books is not None else self.books

        if not books_to_show:
            print("No books to show.")
            return

        for book in books_to_show:
            line = (
                f'[ID {book["id"]}] {book["title"]} by {book["author"]} '
                f'({book["genre"]}) [{book["status"]}]'
            )
            if book["isbn"]:
                line += f' ISBN:{book["isbn"]}'
            if book["status"] == "borrowed":
                line += (
                    f' - borrowed by {book["borrowed_by"]}, '
                    f'due {book["due_date"]}'
                )
            print(line)

    # ----- Borrow / Return -----

    def borrow_book(self, book_id, member_name, loan_days=None):
        member_name = member_name.strip()
        if not member_name:
            return "invalid_member"

        book = self._find_by_id(book_id)
        if not book:
            return "not_found"

        if book["status"] == "borrowed":
            return "already_borrowed"

        loan_days = loan_days if loan_days is not None else self.DEFAULT_LOAN_DAYS
        today = date.today()

        book["status"] = "borrowed"
        book["borrowed_by"] = member_name
        book["borrow_date"] = today.isoformat()
        book["due_date"] = (today + timedelta(days=loan_days)).isoformat()

        return "ok"

    def return_book(self, book_id):
        book = self._find_by_id(book_id)
        if not book:
            return "not_found", 0

        if book["status"] == "available":
            return "not_borrowed", 0

        fee = self._calculate_late_fee(book["due_date"])

        book["status"] = "available"
        book["borrowed_by"] = None
        book["borrow_date"] = None
        book["due_date"] = None

        return "ok", fee

    def _calculate_late_fee(self, due_date_str):
        if not due_date_str:
            return 0
        due = date.fromisoformat(due_date_str)
        today = date.today()
        days_late = (today - due).days
        if days_late <= 0:
            return 0
        return days_late * self.LATE_FEE_PER_DAY

    def overdue_books(self):
        today = date.today()
        overdue = []
        for book in self.books:
            if book["status"] == "borrowed" and book["due_date"]:
                if date.fromisoformat(book["due_date"]) < today:
                    overdue.append(book)
        return overdue

    # ----- Sort / Filter / Search -----

    def sort_books(self, key="title"):
        valid_keys = ("title", "author", "genre", "status", "id")
        if key not in valid_keys:
            print(f"Invalid sort key. Choose from {valid_keys}.")
            return []
        if key == "id":
            return sorted(self.books, key=lambda book: book["id"])
        return sorted(self.books, key=lambda book: book[key].lower())

    def filter_books(self, status="all"):
        if status == "available":
            return [b for b in self.books if b["status"] == "available"]
        elif status == "borrowed":
            return [b for b in self.books if b["status"] == "borrowed"]
        return self.books

    def search_by_author(self, author):
        results = [b for b in self.books if b["author"].lower() == author.lower()]
        if not results:
            print("No books found.")
        return results

    def search_by_genre(self, genre):
        results = [b for b in self.books if b["genre"].lower() == genre.lower()]
        if not results:
            print("No books found.")
        return results

    # ----- Edit -----

    def edit_book(self, book_id, new_title=None, new_author=None,
                  new_about=None, new_genre=None, new_isbn=None):
        book = self._find_by_id(book_id)
        if not book:
            print("Book not found.")
            return False

        if new_isbn:
            if not validate_isbn(new_isbn):
                print(f'Invalid ISBN: "{new_isbn}". Edit cancelled.')
                return False
            book["isbn"] = new_isbn

        if new_title:
            book["title"] = new_title
        if new_author:
            book["author"] = new_author
        if new_about:
            book["about"] = new_about
        if new_genre:
            book["genre"] = new_genre

        print("Book updated.")
        return True

    # ----- Stats -----

    def total_books(self):
        print(f"Total books: {len(self.books)}")
        return len(self.books)

    def borrowed_books(self):
        count = sum(1 for book in self.books if book["status"] == "borrowed")
        print(f"Borrowed books: {count}")
        return count

    def available_books(self):
        count = sum(1 for book in self.books if book["status"] == "available")
        print(f"Available books: {count}")
        return count

    # ----- Persistence -----

    def save(self, filename="library.json"):
        data = {
            "next_id": self._next_id,
            "books": self.books,
        }
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
        print(f'Library saved to "{filename}".')

    def load(self, filename="library.json"):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.books = data.get("books", [])
            self._next_id = data.get("next_id", len(self.books) + 1)
            print(f'Library loaded from "{filename}".')
        except FileNotFoundError:
            self.books = []
            self._next_id = 1
            print("No saved file found. Starting with an empty library.")

    def show_available(self):
        available = [b for b in self.books if b["status"] == "available"]
        if not available:
            print("No available books.")
            return
        for book in available:
            print(f'[ID {book["id"]}] {book["title"]}')