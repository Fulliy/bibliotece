import os
from abc import ABC, abstractmethod

BOOKS_FILE = 'books.txt'
USERS_FILE = 'users.txt'

class Book:
    def __init__(self, title, author, status="доступна"):
        self._title = title  
        self._author = author 
        self._status = status 

    @property
    def title(self):
        return self._title

    @property
    def author(self):
        return self._author

    @property
    def status(self):
        return self._status

    def set_status(self, new_status):
        if new_status in ["доступна", "выдана"]:
            self._status = new_status
        else:
            print(f"Ошибка: Недопустимый статус '{new_status}' для книги.")

    def __str__(self):
        return f"Название: '{self._title}', Автор: {self._author}, Статус: {self._status}"

    def to_file_format(self):
        return f"{self._title}|{self._author}|{self._status}"

class User(ABC):
    def __init__(self, username):
        self._username = username 

    @property
    def username(self):
        return self._username

    @abstractmethod
    def display_menu(self):
        pass

    @abstractmethod
    def perform_action(self, choice, library):
        pass

    def to_file_format(self):
        return f"{self._username}|{self.__class__.__name__.lower()}"

class Librarian(User):
    def __init__(self, username):
        super().__init__(username) 

    def display_menu(self):
        print("\n--- Меню Библиотекаря ---")
        print("1. Добавить новую книгу")
        print("2. Удалить книгу")
        print("3. Зарегистрировать нового пользователя")
        print("4. Просмотреть список всех пользователей")
        print("5. Просмотреть список всех книг")
        print("6. Выйти из системы")
        print("-------------------------")

    def perform_action(self, choice, library):
        if choice == '1':
            title = input("Введите название книги: ")
            author = input("Введите автора книги: ")
            library.add_book(title, author)
        elif choice == '2':
            title = input("Введите название книги для удаления: ")
            library.remove_book(title)
        elif choice == '3':
            new_username = input("Введите имя нового пользователя: ")
            new_role = input("Введите роль нового пользователя (patron/librarian): ").lower()
            library.register_user(new_username, new_role)
        elif choice == '4':
            library.display_all_users()
        elif choice == '5':
            library.display_all_books()
        elif choice == '6':
            print("Выход из аккаунта библиотекаря.")
            return False
        else:
            print("Неверный выбор. Пожалуйста, попробуйте снова.")
        return True

class Patron(User):
    def __init__(self, username, borrowed_books=None):
        super().__init__(username) 
        self._borrowed_books = borrowed_books if borrowed_books is not None else [] 

    @property
    def borrowed_books(self):
        return self._borrowed_books

    def borrow_book(self, book_title):
        if book_title not in self._borrowed_books:
            self._borrowed_books.append(book_title)
            return True
        return False

    def return_book(self, book_title):
        if book_title in self._borrowed_books:
            self._borrowed_books.remove(book_title)
            return True
        return False

    def display_menu(self):
        print("\n--- Меню Пользователя ---")
        print("1. Просмотреть доступные книги")
        print("2. Взять книгу")
        print("3. Вернуть книгу")
        print("4. Просмотреть список взятых мной книг")
        print("5. Выйти из системы")
        print("-------------------------")

    def perform_action(self, choice, library):
        if choice == '1':
            library.display_available_books()
        elif choice == '2':
            title = input("Введите название книги, которую хотите взять: ")
            library.borrow_book_for_patron(title, self.username)
        elif choice == '3':
            title = input("Введите название книги, которую хотите вернуть: ")
            library.return_book_for_patron(title, self.username)
        elif choice == '4':
            self.display_my_borrowed_books()
        elif choice == '5':
            print("Выход из аккаунта пользователя.")
            return False
        else:
            print("Неверный выбор. Пожалуйста, попробуйте снова.")
        return True

    def display_my_borrowed_books(self):
        if not self._borrowed_books:
            print(f"{self.username}, у вас нет взятых книг.")
            return
        print(f"\n--- Книги, взятые {self.username}: ---")
        for title in self._borrowed_books:
            print(f"- {title}")
        print("---------------------------------------")

    def to_file_format(self):
        borrowed_str = ",".join(self._borrowed_books)
        return f"{self._username}|patron|{borrowed_str}"

class Library:
    def __init__(self, books_file=BOOKS_FILE, users_file=USERS_FILE):
        self._books = {}
        self._users = {}
        self._books_file = books_file
        self._users_file = users_file
        self._load_data()

    def _load_data(self):
        if os.path.exists(self._books_file):
            with open(self._books_file, 'r', encoding='utf-8') as f:
                for line in f:
                    parts = line.strip().split('|')
                    if len(parts) == 3:
                        book = Book(parts[0], parts[1], parts[2])
                        self._books[book.title] = book
        else:
            print(f"Файл {self._books_file} не найден. Будет создан новый.")
        if os.path.exists(self._users_file):
            with open(self._users_file, 'r', encoding='utf-8') as f:
                for line in f:
                    parts = line.strip().split('|')
                    if len(parts) >= 2:
                        username = parts[0]
                        role = parts[1]
                        if role == 'librarian':
                            self._users[username] = Librarian(username)
                        elif role == 'patron':
                            borrowed_books = parts[2].split(',') if len(parts) > 2 and parts[2] else []
                            self._users[username] = Patron(username, borrowed_books)
        else:
            print(f"Файл {self._users_file} не найден. Будет создан новый.")

    def _save_data(self):
        with open(self._books_file, 'w', encoding='utf-8') as f:
            for book in self._books.values():
                f.write(book.to_file_format() + '\n')
        with open(self._users_file, 'w', encoding='utf-8') as f:
            for user in self._users.values():
                f.write(user.to_file_format() + '\n')
        print("Данные сохранены.")

    def add_book(self, title, author):
        if title in self._books:
            print(f"Книга с названием '{title}' уже существует.")
            return False
        book = Book(title, author)
        self._books[title] = book
        print(f"Книга '{title}' успешно добавлена.")
        return True

    def remove_book(self, title):
        book = self._books.get(title)
        if not book:
            print(f"Книга '{title}' не найдена.")
            return False
        if book.status == "выдана":
            print(f"Невозможно удалить книгу '{title}', так как она выдана.")
            return False
        del self._books[title]
        print(f"Книга '{title}' успешно удалена.")
        return True

    def register_user(self, username, role):
        if username in self._users:
            print(f"Пользователь с именем '{username}' уже существует.")
            return False
        if role == 'librarian':
            self._users[username] = Librarian(username)
            print(f"Библиотекарь '{username}' успешно зарегистрирован.")
            return True
        elif role == 'patron':
            self._users[username] = Patron(username)
            print(f"Пользователь '{username}' успешно зарегистрирован.")
            return True
        else:
            print("Неверная роль. Доступные роли: 'patron' или 'librarian'.")
            return False

    def get_user(self, username):
        return self._users.get(username)

    def display_all_books(self):
        if not self._books:
            print("В библиотеке пока нет книг.")
            return
        print("\n--- Список всех книг ---")
        for book in self._books.values():
            print(book)
        print("------------------------")

    def display_available_books(self):
        available_books = [book for book in self._books.values() if book.status == "доступна"]
        if not available_books:
            print("В данный момент нет доступных книг.")
            return
        print("\n--- Доступные книги ---")
        for book in available_books:
            print(book)
        print("-----------------------")

    def display_all_users(self):
        if not self._users:
            print("В системе пока нет зарегистрированных пользователей.")
            return
        print("\n--- Список всех пользователей ---")
        for user in self._users.values():
            if isinstance(user, Patron):
                borrowed_count = len(user.borrowed_books)
                print(f"Пользователь: {user.username} (роль: {user.__class__.__name__}, книг взято: {borrowed_count})")
            else:
                print(f"Пользователь: {user.username} (роль: {user.__class__.__name__})")
        print("---------------------------------")

    def borrow_book_for_patron(self, book_title, patron_username):
        book = self._books.get(book_title)
        if not book:
            print(f"Книга '{book_title}' не найдена.")
            return False
        if book.status == "выдана":
            print(f"Книга '{book_title}' уже выдана.")
            return False
        patron = self._users.get(patron_username)
        if not isinstance(patron, Patron):
            print(f"Пользователь '{patron_username}' не является читателем.")
            return False
        if patron.borrow_book(book_title):
            book.set_status("выдана")
            print(f"Пользователь '{patron_username}' успешно взял книгу '{book_title}'.")
            return True
        else:
            print(f"Пользователь '{patron_username}' уже взял книгу '{book_title}'.")
            return False

    def return_book_for_patron(self, book_title, patron_username):
        book = self._books.get(book_title)
        if not book:
            print(f"Книга '{book_title}' не найдена.")
            return False
        patron = self._users.get(patron_username)
        if not isinstance(patron, Patron):
            print(f"Пользователь '{patron_username}' не является читателем.")
            return False
        if book_title not in patron.borrowed_books:
            print(f"Книга '{book_title}' не была взята пользователем '{patron_username}'.")
            return False
        if patron.return_book(book_title):
            book.set_status("доступна")
            print(f"Пользователь '{patron_username}' успешно вернул книгу '{book_title}'.")
            return True
        else:
            print(f"Ошибка при возврате книги '{book_title}' пользователем '{patron_username}'.")
            return False

def main():
    library = Library()

    current_user = None

    while True:
        if current_user is None:
            print("\n--- Добро пожаловать в Библиотеку! ---")
            print("1. Войти как Библиотекарь")
            print("2. Войти как Пользователь")
            print("3. Зарегистрировать нового пользователя (только для библиотекарей)")
            print("4. Выйти из программы")
            role_choice = input("Выберите опцию: ")

            if role_choice == '1' or role_choice == '2':
                username = input("Введите ваше имя пользователя: ")
                user = library.get_user(username)

                if user is None:
                    print("Пользователь не найден. Пожалуйста, зарегистрируйтесь или введите другое имя.")
                elif role_choice == '1' and isinstance(user, Librarian):
                    current_user = user
                    print(f"Добро пожаловать, Библиотекарь {username}!")
                elif role_choice == '2' and isinstance(user, Patron):
                    current_user = user
                    print(f"Добро пожаловать, Пользователь {username}!")
                else:
                    print(f"Пользователь '{username}' зарегистрирован как {user.__class__.__name__}, но вы выбрали другую роль.")
            elif role_choice == '3':
                print("\n--- Регистрация нового пользователя ---")
                new_username = input("Введите имя нового пользователя: ")
                new_role = input("Введите роль нового пользователя (patron/librarian): ").lower()
                library.register_user(new_username, new_role)
            elif role_choice == '4':
                library._save_data()
                print("Спасибо за использование нашей Библиотеки. До свидания!")
                break
            else:
                print("Неверный выбор. Пожалуйста, попробуйте снова.")
        else:
            current_user.display_menu()
            choice = input("Выберите действие: ")
            if not current_user.perform_action(choice, library):
                current_user = None

if __name__ == "__main__":
    main()