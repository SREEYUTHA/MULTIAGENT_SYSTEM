# Beginner‑Friendly Client‑Server Calculator

## Overview

This project is a simple calculator web application that demonstrates a clean separation between a React + TypeScript frontend and a Python FastAPI backend. The frontend provides a responsive UI for entering two numbers and selecting an arithmetic operation. When the user clicks **Calculate**, the request is sent to the backend via a REST API (`POST /api/calculate`). The backend performs the calculation and returns a JSON response containing the result.

The application has no database, authentication, or persistent storage – it is intentionally lightweight and easy to understand.

## Technology Stack

- **Frontend**: React, TypeScript, CSS
- **Backend**: Python, FastAPI
- **Communication**: REST API (HTTP POST)
- **No database**

## Project Structure

```
root/
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   └── ...
└── frontend/
    ├── src/
    │   ├── components/
    │   ├── pages/
    │   └── App.tsx
    ├── package.json
    └── ...
```

## Prerequisites

- Node.js (v18 or newer) and npm
- Python (v3.10 or newer)
- pip

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/calculator-app.git
cd calculator-app
```

### 2. Backend Setup

```bash
cd backend
pip install -r requirements.txt
```

### 3. Frontend Setup

```bash
cd ../frontend
npm install
```

## Running the Application

### 1. Start the Backend

```bash
cd backend
uvicorn main:app --reload --port 8000
```

The backend will be available at `http://localhost:8000`.

### 2. Start the Frontend

```bash
cd ../frontend
npm start
```

The frontend will open in your default browser at `http://localhost:3000`. It will automatically proxy API requests to the backend.

## API Contract

**Endpoint**: `POST /api/calculate`

| Field | Type | Description |
|-------|------|-------------|
| `num1` | number | First operand |
| `num2` | number | Second operand |
| `operation` | string | One of `add`, `subtract`, `multiply`, `divide` (case‑insensitive) |

**Response** (JSON):

| Field | Type | Description |
|-------|------|-------------|
| `success` | boolean | Indicates if the operation succeeded |
| `result` | number | The calculated result (or `null` on error) |
| `message` | string | Human‑readable message |

**Error Cases**

- `400 Bad Request` – Missing or invalid inputs, division by zero, or unsupported operation.

## Testing

The project includes basic unit tests for the backend. To run them:

```bash
cd backend
pytest
```

The frontend can be tested manually by interacting with the UI or by using a tool like Cypress for end‑to‑end tests.

## Project Goals

- Keep the implementation simple and maintainable.
- Perform all calculations on the backend.
- Provide clear error messages and loading states on the frontend.
- Use only the approved technologies and adhere to the API contract.

---

For any questions or contributions, please open an issue or pull request on the repository.