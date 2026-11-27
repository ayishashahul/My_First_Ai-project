# AI Study Notes Assistant

## About the Project

AI Study Notes Assistant is a backend project I developed to make studying and revision easier.

Students often have a lot of notes to study, but preparing summaries and revision questions manually can take time. This project helps with that by using a locally running AI model to turn study notes into useful revision materials.

Users can create an account, log in and submit their notes. The application generates a summary, important points, flashcards and quiz questions based on the submitted content. The notes and generated materials are stored in MongoDB.

## Technologies Used

- Python
- FastAPI – Backend API development
- MongoDB – Database
- Ollama – Running the AI model locally
- Qwen 2.5 (0.5B) – AI model
- JWT – Authentication
- Argon2 – Password hashing
- Pydantic – Data validation

## Features

- User registration and login.
- Password hashing for account security.
- JWT-based authentication.
- Submit study notes through an API.
- Generate summaries and important points.
- Generate flashcards and quiz questions.
- Store notes and study materials in MongoDB.
- View saved notes.
- Delete notes.
- Users can access only their own notes.

## Project Structure

```text
Ai_project/
│
├── app/
│   ├── main.py
│   ├── config.py
│   ├── db.py
│   ├── auth.py
│   ├── models.py
│   └── services.py
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Requirements

Before running this project, make sure you have:

- Python installed.
- MongoDB installed and running.
- Ollama installed.
- Qwen 2.5 (0.5B) model downloaded.

To download the model, run:

```bash
ollama pull qwen2.5:0.5b
```

## How to Run the Project

### 1. Clone the repository

```bash
git clone https://github.com/ayishashahul/My_First_Ai-project.git
```

### 2. Open the project folder

```bash
cd My_First_Ai-project
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment (Windows)

```bash
.venv\Scripts\activate
```

### 5. Install the required packages

```bash
python -m pip install -r requirements.txt
```

### 6. Configure environment variables

Copy `.env.example` and rename the copy to `.env`.

Update the MongoDB settings and add a secure JWT secret.

### 7. Start MongoDB and Ollama

Make sure both are running on your system.

### 8. Start the FastAPI server

```bash
python -m uvicorn app.main:app --reload
```

### 9. Open the API documentation

Open the following address in your browser:

```text
http://127.0.0.1:8000/docs
```

Swagger UI can be used to register users, log in and test the available API endpoints.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register a new user |
| POST | `/auth/login` | Log in and receive an access token |
| POST | `/notes` | Create a note and generate study materials |
| GET | `/notes` | View your saved notes |
| GET | `/notes/{note_id}` | View a particular note |
| DELETE | `/notes/{note_id}` | Delete a note |

The note endpoints require a valid Bearer token.

## Testing

I tested the API using Swagger UI.

The following operations were tested:

- User registration and login.
- Duplicate email registration.
- Login with incorrect credentials.
- Creating study notes.
- Generating study materials using Ollama.
- Viewing and deleting notes.
- Rejecting notes with insufficient content.
- Accessing protected endpoints without authentication.
- Checking whether one user can access another user's notes.

The cross-user access test confirmed that a user cannot access another user's private notes.

## Limitations

This project currently focuses on backend functionality. It does not include a frontend, PDF uploads, cloud deployment or sharing features.

The generated study materials may contain mistakes, so users should review important information before using it for exams or assignments.

## What I Learned

While developing this project, I got practical experience with FastAPI, MongoDB, authentication, API testing and connecting a locally running AI model to a Python application.

It also helped me understand how different backend components work together in an AI-based application.

## GitHub Repository

https://github.com/ayishashahul/My_First_Ai-project