from pydantic import BaseModel, Field

class LLMAnswer(BaseModel):
    found: bool = Field(description="True if the passages contain the answer")
    answer: str = Field(description="Answer in French, based only on the passages")
    used_passages: list[int] = Field(description="Numbers of the passages actually used")

NOT_FOUND = (
    "Je n'ai pas trouvé cette information dans les textes dont je dispose. "
    "Reformule ta question ou consulte les textes officiels (décrets d'application)."
)