from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base
from app.routers import texts, sentiment, topics, trends, propagation, dashboard

Base.metadata.create_all(bind=engine)

app = FastAPI(title="舆情监测平台 API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(texts.router, prefix="/api/v1")
app.include_router(sentiment.router, prefix="/api/v1")
app.include_router(topics.router, prefix="/api/v1")
app.include_router(trends.router, prefix="/api/v1")
app.include_router(propagation.router, prefix="/api/v1")
app.include_router(dashboard.router, prefix="/api/v1")


@app.get("/")
def root():
    return {"message": "舆情监测平台 API 服务运行中"}
