from fastapi import FastAPI

from app.api.chat import router as chat_router

app = FastAPI(
    title="Northstar University Chatbot",  # imaginary university name
    description="University Admission and Student Support Chatbot",
    version="1.0.0"
)


@app.get("/")
async def root():
    return {
        "message": "Northstar University Chatbot API is running!"
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy"
    }
    

app.include_router(chat_router)
