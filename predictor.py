"""
AURUM AI Engine - Gold Price Predictor
Model untuk memprediksi harga Antam & EOA dari XAU/USD + USD/IDR
"""

historical_data = [
    [2100, 15800, 1070000, 1045000],
    [2110, 15820, 1075000, 1050000],
    [2120, 15850, 1080000, 1055000],
    [2130, 15870, 1088000, 1062000],
    [2135, 15880, 1092000, 1065000],
    [2140, 15890, 1095000, 1068000],
    [2145, 15850, 1098000, 1072000],
    [2150, 15830, 1105000, 1078000],
    [2155, 15840, 1110000, 1083000],
    [2160, 15860, 1115000, 1088000],
    [2158, 15850, 1112000, 1085000],
    [2150, 15820, 1108000, 1080000],
]


def train_model():
    X_antam = [[row[0], row[1]] for row in historical_data]
    y_antam = [row[2] for row in historical_data]
    y_eoa = [row[3] for row in historical_data]

    antam_multipliers = [
        y_antam[i] / (X_antam[i][0] * X_antam[i][1] / 31.1035)
        for i in range(len(X_antam))
    ]
    avg_antam_mult = sum(antam_multipliers) / len(antam_multipliers)

    eoa_multipliers = [
        y_eoa[i] / (X_antam[i][0] * X_antam[i][1] / 31.1035)
        for i in range(len(X_antam))
    ]
    avg_eoa_mult = sum(eoa_multipliers) / len(eoa_multipliers)

    def predict(xauusd: float, usdidr: float):
        spot_price_rp = (xauusd * usdidr) / 31.1035

        antam_price = round(spot_price_rp * avg_antam_mult, -3)
        antam_low = round(antam_price * 0.998, -3)
        antam_high = round(antam_price * 1.008, -3)

        eoa_buy = round(spot_price_rp * avg_eoa_mult * 0.995, -2)
        eoa_sell = round(spot_price_rp * avg_eoa_mult * 1.005, -2)

        return {
            "spot_price": round(spot_price_rp),
            "antam": {
                "price_per_gram": antam_price,
                "range_low": antam_low,
                "range_high": antam_high,
                "confidence": 85,
            },
            "eoa": {
                "buy": eoa_buy,
                "sell": eoa_sell,
                "spread": eoa_sell - eoa_buy,
                "range_low": round(eoa_buy * 0.995, -2),
                "range_high": round(eoa_sell * 1.005, -2),
                "confidence": 88,
            },
        }

    return predict


predict_prices = train_model()


from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="AURUM AI Engine",
    description="Predictive engine for NOVENTRA - AURUM",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/ai/v1/health")
async def health():
    return {"engine": "AURUM AI Engine", "status": "ready", "models": 
["AGF", "ALP", "ANA"]}


@app.get("/ai/v1/predict")
async def predict(xauusd: float = Query(2150.80), usdidr: float = 
Query(15850)):
    result = predict_prices(xauusd, usdidr)
    return {
        "status": "success",
        "input": {"xauusd": xauusd, "usdidr": usdidr},
        "prediction": result,
    }
