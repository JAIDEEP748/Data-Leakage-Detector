# AI-Data-Leakage-Detection

## Project Statement

This project is focused on detecting data leakage in machine learning workflows. It uses machine learning technology to analyze datasets, identify leakage risks, and generate meaningful reports.

The solution is designed as a full-stack deployment using FSD (Full Stack Development) principles, with a Python backend and a React frontend.

## Structure

- `backend/` - API, ML models, training scripts, reporting, and utility modules.
- `frontend/` - React UI for uploading datasets, viewing leakage analysis, and showing results.
- `components/` - Reusable UI components.
- `pages/` - Application pages such as home and results.
- `services/` - Frontend API integration.
- `datasets/` - Dataset storage and examples.
- `screenshots/` - Project screenshots and documentation images.

## Run locally

Start the backend from `backend/`:

```bash
python app.py
```

Start the frontend from `frontend/`:

```bash
npm install
npm run dev
```

By default the frontend uses `http://localhost:5001/api`, which matches the backend. Set `VITE_API_BASE_URL` in a frontend `.env` file to use a different API address.

## Test the backend

After installing `backend/requirements.txt`, run:

```bash
cd backend
python -m unittest discover -s tests
```
