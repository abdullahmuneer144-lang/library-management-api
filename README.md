# library-management-api
Backend REST API for a Library Management System using Python, FastAPI, MySQL, and OAuth2/JWT authentication.
# Library Management System API

A RESTful backend API for managing a library's book inventory, member accounts, and book issuing/returning workflows. Built with **FastAPI**, **SQLAlchemy**, and **MySQL**, secured with **JWT Authentication** and role-based access control.

## Features
- **Authentication & Authorization:** OAuth2 password flow with JWT tokens and password hashing (`bcrypt`).
- **Role-Based Access Control:** Separate permissions for **Admin** (manage books, view all records) and **Users** (browse books, view personal issued books).
- **Book Inventory Management:** Add, update, view, and delete books with automatic `available_copies` tracking.
- **Issue & Return System:** Issue books to users with automated due-date calculation (14 days) and restore inventory upon return.

## Tech Stack
- **Backend:** Python, FastAPI, Uvicorn
- **Database & ORM:** MySQL, SQLAlchemy, PyMySQL
- **Validation & Security:** Pydantic, Python-JOSE (JWT), Passlib

## API Endpoints

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/users` | Public | Register a new user or admin |
| `POST` | `/login` | Public | Authenticate and receive a JWT access token |
| `GET` | `/books` | Authenticated | List all available books |
| `POST` | `/books` | Admin | Add a new book to the library |
| `PUT` | `/books/{id}` | Admin | Update book details |
| `DELETE` | `/books/{id}` | Admin | Delete a book (if not currently issued) |
| `POST` | `/issue` | Admin | Issue a book to a user |
| `POST` | `/return` | Admin | Mark an issued book as returned |
| `GET` | `/my_book` | Authenticated | View books currently issued to the logged-in user |

## Local Setup

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/abdullahmuneer144-lang/library-management-api.git](https://github.com/abdullahmuneer144-lang/library-management-api.git)
   cd library-management-api
