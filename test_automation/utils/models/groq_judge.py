
import json
import os
from typing import Any

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from pydantic import BaseModel

from deepeval.models import DeepEvalBaseLLM


load_dotenv()


class GroqJudge(DeepEvalBaseLLM):

    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        self.model_name = os.getenv("GROQ_JUDGE_MODEL")

        if not self.api_key:
            raise ValueError("GROQ_API_KEY is not configured.")

        if not self.model_name:
            raise ValueError("GROQ_JUDGE_MODEL is not configured.")

        self.model = self.load_model()

    def load_model(self):
        return ChatGroq(
            model=self.model_name,
            api_key=self.api_key,
            temperature=0,
            max_retries=2,
            timeout=60,
        )

    def generate(
        self,
        prompt: str,
        schema: type[BaseModel] | None = None,
    ) -> str:
        if schema:
            return self._generate_structured(prompt, schema)

        response = self.model.invoke(prompt)
        return response.content

    async def a_generate(
        self,
        prompt: str,
        schema: type[BaseModel] | None = None,
    ) -> str:
        if schema:
            response = await self.model.ainvoke(
                self._structured_prompt(prompt, schema)
            )
            return self._parse_structured_response(response, schema)

        response = await self.model.ainvoke(prompt)
        return response.content

    @staticmethod
    def _structured_prompt(prompt: str, schema: type[BaseModel]) -> str:
        schema_definition = (
            schema.model_json_schema()
            if hasattr(schema, "model_json_schema")
            else schema.schema()
        )
        return (
            f"{prompt}\n\n"
            "Return only one valid JSON object matching this schema. "
            "Do not use Markdown fences or additional commentary.\n"
            f"JSON schema:\n{json.dumps(schema_definition)}"
        )

    def _generate_structured(
        self,
        prompt: str,
        schema: type[BaseModel],
    ) -> Any:
        response = self.model.invoke(self._structured_prompt(prompt, schema))
        return self._parse_structured_response(response, schema)

    @staticmethod
    def _parse_structured_response(
        response: Any,
        schema: type[BaseModel],
    ) -> BaseModel:
        content = response.content if hasattr(response, "content") else str(response)
        content = str(content).strip()

        if content.startswith("```"):
            content = content.strip("`").strip()
            if content.lower().startswith("json"):
                content = content[4:].strip()

        start = content.find("{")
        end = content.rfind("}")
        if start < 0 or end <= start:
            raise ValueError("Groq judge did not return a JSON object.")

        payload = json.loads(content[start : end + 1])
        if hasattr(schema, "model_validate"):
            return schema.model_validate(payload)
        return schema.parse_obj(payload)

    def get_model_name(self) -> str:
        return self.model_name
