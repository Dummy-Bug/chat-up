from typing import Literal

from pydantic import BaseModel, Field

type MemoryType = Literal["semantic", "episodes", "profile", "procedural"]


class Episode(BaseModel):
    """One meaningful situation: what happened, the reasoning, the action and the result."""

    observation: str = Field(
        ..., description="The situation or context: what was happening and what the user asked for."
    )
    thoughts: str = Field(
        ..., description="The reasoning that led to the chosen action: why it made sense at that moment."
    )
    action: str = Field(
        ..., description="What the assistant actually did or answered in that situation."
    )
    result: str = Field(
        ..., description="How it turned out and what was learned, including whether the user was satisfied."
    )


class UserProfile(BaseModel):
    """Everything known about the user, gathered over time."""

    name: str | None = Field(default=None, description="The name the user likes to be called.")
    language: str | None = Field(default=None, description="The language the user speaks or prefers replies in.")
    timezone: str | None = Field(default=None, description="The user's timezone, for example Asia/Kolkata.")
    age: int | None = Field(default=None, description="The user's age in years, only if they said it.")
    gender: str | None = Field(default=None, description="The user's gender, only if they said it.")
    location: str | None = Field(default=None, description="The city or country where the user lives.")
    occupation: str | None = Field(default=None, description="The user's job, role or field of study.")
    interests: list[str] = Field(default=[], description="Topics, hobbies or activities the user enjoys.")
    goals: list[str] = Field(default=[], description="What the user is trying to achieve or learn.")
    preferences: list[str] = Field(default=[], description="Things the user likes or wants done a certain way.")
    constraints: list[str] = Field(
        default=[], description="Limits the user works within, such as budget, time or tools they cannot use."
    )
    communication_style: str | None = Field(
        default=None, description="How the user likes answers: short or detailed, formal or casual."
    )
    expertise_areas: list[str] = Field(default=[], description="Subjects the user already knows well.")
    notes: str | None = Field(default=None, description="Anything useful about the user that fits no other field.")


class SemanticFact(BaseModel):
    """One fact about the user or the world, with its category and optional context."""

    category: str = Field(..., description="The kind of fact, such as health, work, family or hobby.")
    fact: str = Field(..., description="The fact itself, written as one short clear statement.")
    context: str | None = Field(
        default=None, description="Where the fact came from or when it applies, if that matters."
    )


class ProceduralBehavior(BaseModel):
    """Rules for how the assistant should act, learned from interactions that went well."""

    rules: str = Field(
        ..., description="Rules for how the assistant should behave, learned from interactions that went well."
    )
