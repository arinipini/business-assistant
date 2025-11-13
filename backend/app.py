from fastapi import FastAPI
from pydantic import BaseModel
import openai
import os
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware

# Загружаем переменные окружения
load_dotenv()

app = FastAPI(title="Business Assistant API")

# Разрешаем CORS для фронтенда
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str
    category: str = "general"


# Бизнес-промпты для разных категорий
BUSINESS_PROMPTS = {
    "marketing": """Ты эксперт по маркетингу для малого бизнеса. Помогай с созданием постов для соцсетей, планированием рекламных кампаний. Отвечай кратко и практично.""",
    "legal": """Ты юридический консультант для предпринимателей. Помогай с договорами, регистрацией бизнеса. Уточняй, что это рекомендации, а не юридическая консультация.""",
    "finance": """Ты финансовый советник для малого бизнеса. Помогай с расчетом прибыли, планированием бюджета. Давай конкретные формулы.""",
    "general": """Ты универсальный помощник для владельцев малого бизнеса. Отвечай дружелюбно и полезно.""",
}


@app.post("/chat")
async def chat_with_assistant(request: ChatRequest):
    try:
        openai.api_key = os.getenv("OPENAI_API_KEY")
        if not openai.api_key:
            return {"response": "❌ API ключ не настроен"}

        system_prompt = BUSINESS_PROMPTS.get(
            request.category, BUSINESS_PROMPTS["general"]
        )

        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": request.message},
            ],
            temperature=0.7,
            max_tokens=500,
        )

        return {
            "response": response.choices[0].message.content,
            "category": request.category,
        }

    except Exception as e:
        return {"response": f"❌ Ошибка: {str(e)}"}


@app.get("/")
async def root():
    return {"message": "🚀 Business Assistant API работает!", "version": "1.0"}


@app.get("/categories")
async def get_categories():
    return {"categories": list(BUSINESS_PROMPTS.keys())}


@app.get("/templates")
async def get_templates():
    templates = {
        "marketing": ["Пост для Instagram", "Текст для email рассылки"],
        "legal": ["Договор аренды", "Соглашение о конфиденциальности"],
        "finance": ["Шаблон бюджета", "Отчет о прибылях"],
    }
    return templates


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
