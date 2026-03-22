# FASTAPIProject - Medical Appointment System

A robust backend system built using FastAPI for managing doctors and appointments in a medical clinic. This project serves as the final assignment demonstrating core FastAPI concepts.

## Features Included
- **GET APIs**: Retrieve lists and specific resources.
- **POST + Pydantic Validation**: Robust payload handling and validation constraints (e.g., minimum lengths, minimum digits).
- **Helper Functions**: Modular code with reusable filter and calculation logic. 
- **CRUD Operations**: Complete data handling lifecycle.
- **Multi-step workflows**: Complete lifecycle flow of booking an appointment from taking a reservation, confirming it, or cancelling.
- **Advanced Features**: Full pagination, keyword search, and flexible sorting logic.

## How to run locally
1. Install requirements:
`pip install -r requirements.txt`

2. Run tests:
`uvicorn main:app --reload`

3. Go to http://127.0.0.1:8000/docs to explore and execute the backend APIs!
