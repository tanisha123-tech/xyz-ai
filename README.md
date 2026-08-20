# XYZ AI - School AI Assistant

## Objective

XYZ AI is an AI-powered school assistant designed for Students,
Parents, Teachers, and School Management.

## Features

- AI-powered school assistant
- Student attendance
- Parent child-attendance queries
- Teacher attendance marking
- Principal attendance analytics
- Chat interaction
- Voice input
- Text-to-Speech
- JWT authentication
- Role-based authorization
- Mock school APIs
- Local AI using Ollama and Llama 3.2
- FastAPI Swagger documentation

## Technologies

- Python
- FastAPI
- Ollama
- Llama 3.2
- HTML
- CSS
- JavaScript
- JWT
- OAuth2

## Project Structure

```text
xyz-ai/
├── backend/
│   ├── ai/
│   ├── auth/
│   ├── mock_data/
│   └── main.py
├── frontend/
│   └── index.html
└── README.md

## How to Run

### Backend

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install fastapi uvicorn python-jose python-multipart
python -m uvicorn main:app --reload
