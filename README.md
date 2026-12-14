# 📚 Library Management System

A web-based Library Management System developed using Python, Flask, SQLite and HTML.

This project helps manage library operations digitally, including book management, student management, and book issue and return records.

## 🚀 Features

### 📖 Book Management
- Add new books
- View all books
- Edit book details
- Delete books
- Manage book quantities

### 👨‍🎓 Student Management
- Add new students
- View all students
- Edit student details
- Delete student records

### 📚 Issue Book Management
- Issue books to students
- Select students and books
- Enter issue date
- Enter return date
- Automatically decrease available book quantity

### 🔄 Return Book Management
- Return issued books
- Automatically update book status
- Increase available book quantity
- Prevent duplicate book returns

### 📋 Issue Records
- View all issue records
- View student names
- View book names
- View issue dates
- View return dates
- Check issue status

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend Programming |
| Flask | Web Framework |
| SQLite | Database |
| HTML | Frontend |

---

## 📂 Project Structure

```text
Library-Management-System/
│
├── app.py
├── library.db
│
└── templates/
    ├── index.html
    ├── books.html
    ├── students.html
    ├── issue.html
    ├── records.html
    ├── edit_book.html
    └── edit_student.html