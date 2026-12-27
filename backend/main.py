import json, os
from pathlib import Path
from typing import Literal
import joblib, numpy as np, pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from features import clean, engineer

HERE = Path(__file__).parent
model = joblib.load(HERE / "car_price_model.joblib")
options = json.loads((HERE / "options.json").read_text())

app = FastAPI(title="Car Price API")
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(","),
                   allow_methods=["GET", "POST"], allow_headers=["*"])

class Car(BaseModel):
    standard_make: str
    standard_model: str
    vehicle_condition: Literal["USED", "NEW"]
    year_of_registration: int = Field(ge=1950, le=2020)
    mileage: float = Field(ge=0, le=500_000)
    standard_colour: str
    body_type: str
    fuel_type: str
    crossover_car_and_van: bool = False

@app.get("/")
def health():
    return {"status": "ok"}

@app.get("/options")
def get_options():
    return options

@app.post("/predict")
def predict(car: Car):
    if car.standard_model not in options["models"].get(car.standard_make, []):
        raise HTTPException(422, "Unknown make and model combination")
    row = pd.DataFrame([{**car.model_dump(), "reg_code": np.nan}])
    return {"price": round(float(model.predict(engineer(clean(row)))[0]))}
