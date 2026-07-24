import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox

import customtkinter as ctk

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from MyLibrary.Library import Library, validate_isbn  # noqa: E402


ctk.set_appearance_mode("light")       # "light" / "dark" / "system"
ctk.set_default_color_theme("blue")    # "blue" / "green" / "dark-blue"


def GUIstup():
    """راه‌اندازی و باز کردن پنجره‌ی گرافیکی کتابخانه با CustomTkinter."""

    library = Library()
    library.load()

    root = ctk.CTk()
    root.title("Library Management System")
    root.geometry("1100x740")

    # ===== هدر =====
    header = ctk.CTkFrame(root, fg_color="transparent")
    header.pack(fill="x", padx=24, pady=(20, 8))

    ctk.CTkLabel(
        header, text="📚 Library Management System",
        font=ctk.CTkFont(size=22, weight="bold")
    ).pack(anchor="w")
    ctk.CTkLabel(
        header, text="Manage your books, members, and due dates.",
        font=ctk.CTkFont(size=13), text_color="gray50"
    ).pack(anchor="w")

    # ===== پنل فرم =====
    form_panel = ctk.CTkFrame(root, corner_radius=14)
    form_panel.pack(fill="x", padx=24, pady=10)

    entries = {}

    def add_field(parent, row, col, label_text, width=220):
        ctk.CTkLabel(parent, text=label_text, font=ctk.CTkFont(size=12, weight="bold")).grid(
            row=row * 2, column=col, sticky="w", padx=14, pady=(12, 2)
        )
        entry = ctk.CTkEntry(parent, width=width, corner_radius=8)
        entry.grid(row=row * 2 + 1, column=col, sticky="w", padx=14, pady=(0, 8))
        return entry

    entries["id"] = add_field(form_panel, 0, 0, "Book ID")
    entries["title"] = add_field(form_panel, 0, 1, "Title")
    entries["author"] = add_field(form_panel, 0, 2, "Author")

    entries["genre"] = add_field(form_panel, 1, 0, "Genre")
    entries["about"] = add_field(form_panel, 1, 1, "About")
    entries["isbn"] = add_field(form_panel, 1, 2, "ISBN")

    entries["member"] = add_field(form_panel, 2, 0, "Member (for borrow)")

    id_entry = entries["id"]
    title_entry = entries["title"]
    author_entry = entries["author"]
    genre_entry = entries["genre"]
    about_entry = entries["about"]
    isbn_entry = entries["isbn"]
    member_entry = entries["member"]

    # ===== دکمه‌ها =====
    button_bar = ctk.CTkFrame(root, fg_color="transparent")
    button_bar.pack(fill="x", padx=24, pady=(4, 8))

    def clear_form():
        for e in entries.values():
            e.delete(0, tk.END)

    def get_selected_id():
        raw = id_entry.get().strip()
        if not raw.isdigit():
            messagebox.showwarning("Invalid ID", "Enter or select a valid numeric Book ID.")
            return None
        return int(raw)

    def add_book():
        title = title_entry.get().strip()
        author = author_entry.get().strip()
        genre = genre_entry.get().strip()
        about = about_entry.get().strip()
        isbn = isbn_entry.get().strip()

        if not title or not author:
            messagebox.showwarning("Missing info", "Title and Author are required.")
            return

        if isbn and not validate_isbn(isbn):
            messagebox.showwarning("Invalid ISBN", f'"{isbn}" is not a valid ISBN-10/ISBN-13.')
            return

        new_id = library.add_book(title, author, about, genre, isbn)
        refresh_table()
        clear_form()
        messagebox.showinfo("Added", f"Book added with ID {new_id}.")

    def delete_book():
        book_id = get_selected_id()
        if book_id is None:
            return
        removed = library.remove_book(book_id)
        refresh_table()
        clear_form()
        if not removed:
            messagebox.showinfo("Not found", f"Book with ID {book_id} not found.")

    def borrow_book():
        book_id = get_selected_id()
        if book_id is None:
            return
        member = member_entry.get().strip()
        result = library.borrow_book(book_id, member)
        refresh_table()

        if result == "ok":
            messagebox.showinfo("Borrowed", "Book borrowed successfully.")
        elif result == "not_found":
            messagebox.showinfo("Not found", f"Book with ID {book_id} not found.")
        elif result == "already_borrowed":
            messagebox.showinfo("Unavailable", "This book is already borrowed.")
        elif result == "invalid_member":
            messagebox.showwarning("Missing info", "Member name is required to borrow.")

    def return_book():
        book_id = get_selected_id()
        if book_id is None:
            return
        status, fee = library.return_book(book_id)
        refresh_table()

        if status == "ok":
            if fee > 0:
                messagebox.showinfo("Returned", f"Book returned.\nLate fee: {fee}")
            else:
                messagebox.showinfo("Returned", "Book returned. No late fee.")
        elif status == "not_found":
            messagebox.showinfo("Not found", f"Book with ID {book_id} not found.")
        elif status == "not_borrowed":
            messagebox.showinfo("Info", "This book was not borrowed.")

    def edit_book():
        book_id = get_selected_id()
        if book_id is None:
            return

        new_title = title_entry.get().strip() or None
        new_author = author_entry.get().strip() or None
        new_about = about_entry.get().strip() or None
        new_genre = genre_entry.get().strip() or None
        new_isbn = isbn_entry.get().strip() or None

        updated = library.edit_book(book_id, new_title, new_author, new_about, new_genre, new_isbn)
        refresh_table()

        if updated:
            clear_form()
            messagebox.showinfo("Updated", "Book updated.")
        else:
            messagebox.showinfo("Not found", "Book not found or ISBN invalid (check console).")

    def save():
        library.save()
        messagebox.showinfo("Saved", "Books Saved Successfully")

    def show_overdue():
        overdue = library.overdue_books()
        if not overdue:
            messagebox.showinfo("Overdue", "No overdue books.")
            return
        lines = [
            f'ID {b["id"]}: "{b["title"]}" — borrowed by {b["borrowed_by"]}, due {b["due_date"]}'
            for b in overdue
        ]
        messagebox.showinfo("Overdue books", "\n".join(lines))

    ctk.CTkButton(button_bar, text="➕ Add", fg_color="#3fa66c", hover_color="#2f8555",
                  command=add_book, width=110).pack(side="left", padx=4)
    ctk.CTkButton(button_bar, text="🗑 Delete", fg_color="#e05263", hover_color="#c23f4d",
                  command=delete_book, width=110).pack(side="left", padx=4)
    ctk.CTkButton(button_bar, text="📖 Borrow", command=borrow_book, width=110).pack(side="left", padx=4)
    ctk.CTkButton(button_bar, text="↩ Return", command=return_book, width=110).pack(side="left", padx=4)
    ctk.CTkButton(button_bar, text="✏ Edit", command=edit_book, width=110).pack(side="left", padx=4)
    ctk.CTkButton(button_bar, text="💾 Save", fg_color="gray40", hover_color="gray30",
                  command=save, width=110).pack(side="left", padx=4)
    ctk.CTkButton(button_bar, text="⏰ Overdue", fg_color="gray40", hover_color="gray30",
                  command=show_overdue, width=110).pack(side="left", padx=4)
    ctk.CTkButton(button_bar, text="Clear form", fg_color="gray40", hover_color="gray30",
                  command=clear_form, width=110).pack(side="left", padx=4)

    # ===== نوار جستجو/فیلتر =====
    search_bar = ctk.CTkFrame(root, fg_color="transparent")
    search_bar.pack(fill="x", padx=24, pady=(4, 10))

    ctk.CTkLabel(search_bar, text="🔍 Search:").pack(side="left", padx=(0, 6))
    search_var = tk.StringVar()
    ctk.CTkEntry(search_bar, textvariable=search_var, width=260).pack(side="left", padx=(0, 20))

    ctk.CTkLabel(search_bar, text="Status:").pack(side="left", padx=(0, 6))
    status_var = tk.StringVar(value="all")
    status_menu = ctk.CTkOptionMenu(search_bar, variable=status_var, values=["all", "available", "borrowed"])
    status_menu.pack(side="left")

    # ===== جدول (Treeview هنوز از ttk استفاده می‌کنه چون CustomTkinter جدول نداره) =====
    table_frame = ctk.CTkFrame(root, corner_radius=14)
    table_frame.pack(fill="both", expand=True, padx=24, pady=(0, 20))

    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Modern.Treeview", background="white", fieldbackground="white",
                     rowheight=28, font=("Segoe UI", 10), borderwidth=0)
    style.configure("Modern.Treeview.Heading", background="#3f6fd1", foreground="white",
                     font=("Segoe UI", 10, "bold"), padding=(6, 8))
    style.map("Modern.Treeview", background=[("selected", "#3f6fd1")], foreground=[("selected", "white")])

    columns = ("ID", "Title", "Author", "Genre", "ISBN", "Status", "Borrowed By", "Due Date")
    widths = {
        "ID": 50, "Title": 180, "Author": 140, "Genre": 100,
        "ISBN": 120, "Status": 90, "Borrowed By": 110, "Due Date": 100
    }

    tree_scroll = ttk.Scrollbar(table_frame, orient="vertical")
    tree = ttk.Treeview(
        table_frame, columns=columns, show="headings",
        style="Modern.Treeview", yscrollcommand=tree_scroll.set
    )
    tree_scroll.configure(command=tree.yview)

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=widths[col], anchor="w")

    tree.pack(side="left", fill="both", expand=True, padx=(14, 0), pady=14)
    tree_scroll.pack(side="right", fill="y", pady=14, padx=(0, 14))

    tree.tag_configure("available_row", background="#e9f7ef")
    tree.tag_configure("borrowed_row", background="#fdecef")

    status_label = ctk.CTkLabel(root, text="", text_color="gray50")
    status_label.pack(anchor="w", padx=28, pady=(0, 14))

    def refresh_table():
        for item in tree.get_children():
            tree.delete(item)

        query = search_var.get().strip().lower()
        status_filter = status_var.get()

        shown = 0
        for book in library.books:
            if status_filter != "all" and book["status"] != status_filter:
                continue
            if query:
                haystack = f'{book["title"]} {book["author"]} {book["genre"]}'.lower()
                if query not in haystack:
                    continue

            tag = "available_row" if book["status"] == "available" else "borrowed_row"
            tree.insert(
                "", "end",
                values=(
                    book["id"], book["title"], book["author"], book["genre"],
                    book["isbn"], book["status"], book["borrowed_by"] or "", book["due_date"] or ""
                ),
                tags=(tag,)
            )
            shown += 1

        total = len(library.books)
        available = sum(1 for b in library.books if b["status"] == "available")
        borrowed = total - available
        status_label.configure(
            text=f"Showing {shown} of {total} books   •   {available} available   •   {borrowed} borrowed"
        )

    def on_search_change(*_args):
        refresh_table()

    def on_row_select(_event):
        selection = tree.selection()
        if not selection:
            return
        values = tree.item(selection[0], "values")
        book_id = int(values[0])
        book = library._find_by_id(book_id)
        if not book:
            return

        clear_form()
        id_entry.insert(0, book["id"])
        title_entry.insert(0, book["title"])
        author_entry.insert(0, book["author"])
        genre_entry.insert(0, book["genre"])
        about_entry.insert(0, book["about"])
        isbn_entry.insert(0, book["isbn"])

    search_var.trace_add("write", on_search_change)
    status_menu.configure(command=lambda _choice: refresh_table())
    tree.bind("<<TreeviewSelect>>", on_row_select)

    refresh_table()
    root.mainloop()


if __name__ == "__main__":
    GUIstup()