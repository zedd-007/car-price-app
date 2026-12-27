# Car Price Predictor

A web app that estimates the advertised selling price of a UK vehicle from its make, model, age, mileage and other details.

**Live demo:** (https://carprice-app.vercel.app/)

## Overview

The model was trained on about 402,000 vehicle adverts collected in 2020. The raw dataset is not included in this repository.

- **Frontend:** React (Vite), hosted on Vercel
- **Backend:** FastAPI, hosted on Render
- **Model:** scikit-learn histogram gradient boosting, trained on log(price)

## Approach

1. **Cleaning:** fix impossible registration years, recover missing years from registration codes, and remove duplicates and placeholder prices.
2. **Features:** vehicle age, mileage, miles per year, make, make and model, colour, body type, fuel type and two flags.
3. **Leakage prevention:** imputation and encoding are fitted inside a scikit-learn pipeline, on training data only.
4. **Model selection:** polynomial Ridge, decision tree, random forest and gradient boosting, compared with cross-validation against a median baseline.

## Results

Holdout results, with each model trained on the same 80,000 rows:

| Model | MAE | Median % error |
|---|---|---|
| Median baseline | £9,826 | 46.6% |
| Polynomial Ridge | £3,590 | 15.8% |
| Decision tree | £2,688 | 11.6% |
| Random forest | £2,268 | 9.9% |
| Gradient boosting | £2,415 | 10.0% |

Gradient boosting had the lowest cross-validation error and a model file under 1 MB, so it was chosen for deployment. Retrained on the full development set, it reached a holdout **MAE of £2,274** and a **median error of 9.6%**.

## Run locally

Requires Python 3.12 and Node.js.

Backend (Windows):

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

On macOS or Linux, activate with `source venv/bin/activate`.

Frontend, in a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

## Configuration

| Variable | Where | Purpose |
|---|---|---|
| `VITE_API_URL` | Frontend | Backend URL (defaults to `http://localhost:8000`) |
| `ALLOWED_ORIGINS` | Backend | Comma-separated frontend URLs allowed by CORS |

## API

| Method | Path | Description |
|---|---|---|
| GET | `/` | Health check |
| GET | `/options` | Makes, models and other dropdown values |
| POST | `/predict` | Returns the estimated price |

## Project structure

```
backend/    FastAPI app, feature code and saved model
frontend/   React app
```

## Limitations

- Prices reflect 2020 adverts, not current market values or final sale prices.
- Predictions are less reliable for rare, classic and very expensive cars.
- Condition, service history, trim and engine size are not in the data.

## Author

Zaid Chikte, MSc Artificial Intelligence, Manchester Metropolitan University
