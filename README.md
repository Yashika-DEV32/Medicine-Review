# MediReview – AI-Powered Medicine Safety Intelligence Platform

An AI-powered medicine safety intelligence platform designed to analyze patient medicine reviews, identify potential adverse drug reactions, and extract important medical information using Machine Learning and Natural Language Processing.

## Overview

MediReview helps analyze patient-reported medicine experiences by combining machine learning predictions, medical entity extraction, and human reviewer assessments.

The platform processes patient narratives to classify potential side effects and extract relevant information such as medicines, diseases, and symptoms. It also maintains review history and allows authorized users to assess automated predictions.

## Key Features

- **Automated Review Classification:** Classifies patient reviews into Side Effect, No Side Effect, and Neutral categories using Machine Learning.
- **Medical Entity Extraction:** Uses GLiNER-based Named Entity Recognition (NER) to identify medicines, diseases, and symptoms from patient narratives.
- **Human Review Assessment:** Allows reviewers to independently assess automated predictions and record assessment notes.
- **Review Management:** Supports creating, viewing, updating, and managing patient medicine reviews.
- **User Authentication:** Implements JWT-based authentication for secure access.
- **Review History:** Maintains user-specific prediction history.
- **PDF Review Extraction:** Extracts text from supported text-based PDF documents for analysis.
- **REST API Integration:** Uses FastAPI to connect the frontend with backend services.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python, JavaScript |
| Frontend | React.js, HTML, CSS |
| Backend | FastAPI |
| Database | MySQL |
| ORM | SQLAlchemy |
| Machine Learning | Scikit-learn |
| NLP / NER | GLiNER |
| Deep Learning Framework | PyTorch |
| Authentication | JWT |
| API Communication | REST APIs, Axios |
| Development Tools | VS Code, Git, GitHub, MySQL Workbench |

## Machine Learning Approach

MediReview uses a text classification pipeline to analyze patient medicine reviews.

### 1. Text Classification

The classification pipeline uses:

- TF-IDF Vectorization
- Unigrams and Bigrams
- Trained Machine Learning Classification Model
- Three prediction categories:
  - Side Effect
  - No Side Effect
  - Neutral

The trained model and preprocessing artifacts are loaded by the FastAPI backend for prediction.

### 2. Medical Named Entity Recognition

The platform uses the `urchade/gliner_small-v2.1` model to extract medical entities.

**Entity categories:**
- Medicine
- Disease
- Symptom

Extracted entities are maintained separately from manually provided review information.

### 3. Human Assessment

Automated predictions and human assessments are stored separately to support independent review and validation.

Supported assessment categories include:

- Side Effect Confirmed
- No Side Effect Identified
- Requires Further Review

## System Architecture

```text
                 React Frontend
                       |
                       | Axios / REST API
                       |
                 FastAPI Backend
                       |
          +------------+------------+
          |            |            |
      ML Model      GLiNER       Authentication
      Prediction    Entity       JWT
                    Extraction
          |            |
          +------------+
                       |
                 SQLAlchemy ORM
                       |
                  MySQL Database
                       |
          +------------+------------+
          |            |            |
      Review Data  Extracted     User-specific
                   Entities      History
                       |
                Human Assessment
```

## Project Structure

```text
Medicine-Review/
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── .env.example
│
├── fastapi_service/
│   ├── app/
│   │   ├── routers/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── ml/
│   │   ├── models/
│   │   ├── database.py
│   │   ├── config.py
│   │   └── main.py
│   │
│   └── requirements.txt
│
├── django_service/
│   └── Previous frontend implementation
│
├── .gitignore
└── README.md
```

*The structure above summarizes the main project directories; individual files may vary.*

## Installation and Setup

### Prerequisites

- Python 3.10+
- Node.js and npm
- MySQL Server
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/Yashika-DEV32/Medicine-Review.git

cd Medicine-Review
```

### 2. Backend Setup

Navigate to the FastAPI service:

```bash
cd fastapi_service
```

Create and activate a virtual environment:

```bash
python -m venv venv
```

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the backend configuration location expected by the application.

Configure the following variables using your own MySQL credentials and JWT secret:

```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=your_database_name

SECRET_KEY=your_secret_key
```

Use the variable names expected by your application configuration. Never commit actual credentials or secret keys to GitHub.

### 4. Start the FastAPI Backend

```bash
uvicorn app.main:app --reload --port 8001
```

Backend URL:

```text
http://localhost:8001
```

API documentation:

```text
http://localhost:8001/docs
```

### 5. Frontend Setup

Open a separate terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Configure the frontend API URL in `.env`:

```env
VITE_API_URL=http://localhost:8001
```

Start the React development server:

```bash
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

## API Functionality

The FastAPI backend provides REST endpoints for:

| Functionality | Method | Endpoint |
|---|---|---|
| Health Check | GET | `/` |
| Create Prediction | POST | `/` |
| Get Review History | GET | `/reviews` |
| Get Review Details | GET | `/reviews/{id}` |
| Update Review | PUT | `/reviews/{id}` |
| Partial Review Update | POST | `/reviews/{id}/partial-update` |
| Extract PDF Text | POST | `/extract-pdf` |

Authentication endpoints are also provided through the authentication router.

Refer to the FastAPI Swagger documentation at `/docs` for the available request parameters and response schemas.

## Security and Data Management

- JWT-based user authentication.
- User-specific review history.
- Environment-based database configuration.
- Separation of automated predictions and human assessments.
- Separate storage for extracted medical entities.
- Input validation for review content and uploaded PDF files.

## Screenshots

Add application screenshots here to demonstrate the main features.

Suggested screenshots:

1. Login and Registration
2. Review Submission
3. Automated Prediction Results
4. Extracted Medical Entities
5. Review History
6. Review Details and Human Assessment

Example:

```markdown
![Login Page](screenshots/login.png)

![Prediction Results](screenshots/prediction.png)

![Review History](screenshots/history.png)
```

## Future Enhancements

- Improve machine learning classification performance.
- Expand medical terminology and entity recognition.
- Enhance model evaluation and validation.
- Add advanced review analytics and reporting.
- Improve deployment and scalability.
- Strengthen automated and human assessment workflows.

## Project Information

**Project Name:** MediReview

**Domain:** Artificial Intelligence, Machine Learning, Healthcare Technology, NLP

**GitHub Repository:** https://github.com/Yashika-DEV32/Medicine-Review

**Developer:** Yashika Baloria

---

*Disclaimer: MediReview is an educational and analytical project. Its automated predictions are not a substitute for professional medical advice, diagnosis, or clinical decision-making.*
