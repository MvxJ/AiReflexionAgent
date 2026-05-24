from typing import List

from pydantic import BaseModel, Field


class Reflection(BaseModel):
    missing: str = Field(description='Critique of what is missing.')
    superfluous: str = Field(description='Critique of what is superfluous.')


class AnswerQuestion(BaseModel):
    """Answer Question."""
    answer: str = Field(description='~250 word detailed answer to the question.')
    reflection: Reflection = Field(description='Your reflection on the initial answer.')
    search_queries: List[str] = Field(
        description='1-3 search queries for researching improvements to address the critique of your current answer'
    )
    id: str = Field(description='The id of current call.')


class ReviseAnswer(AnswerQuestion):
    """Revise Answer Question."""
    references: List[str] = Field(
        description='Links to citations relating to the revised answer.'
    )