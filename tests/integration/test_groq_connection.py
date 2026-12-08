
from app.config.llm import get_llm


def test_groq_connection():
    llm = get_llm()

    response = llm.invoke(
        "Reply with exactly: Groq connection successful"
    )

    assert response.content
    assert isinstance(response.content, str)
