'''
pydantic has runtime validation
'''
from pydantic import BaseModel, Field

class Actor(BaseModel):
    actor_name: str = Field(description="Actor name")
    role: str = Field(description="Role character of the actor in Movie")

class MovieDetails(BaseModel):
    title: str = Field(description="Movie title")
    details: str = Field(description="Short details about the movie")
    plot: str = Field(description="What is the movie plot")
    year: int = Field(description="The year whe Movie was Released")
    casts: list[Actor]
    budget: float = Field(description="What was the budget in Million USD")
    rating: float = Field(description="What was critics rating")
    director: str = Field(description="Who directed the movie")

class MoveInfo(BaseModel):
    title: str = Field(description="Movie title")
    details: str = Field(description="Short details about the movie in 1 paragrah")
    plot: str = Field(description="What is the movie plot")
    year: int = Field(description="The year whe Movie was Released")
    director: str = Field(description="Who directed the movie")
    rating: float = Field(description="What was critics rating")
    earning: float = Field(description="How much earn around the world in Million")