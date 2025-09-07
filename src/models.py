from pydantic import BaseModel, Field
from typing import List, Optional


class CourseInfo(BaseModel):
    """
    Structured course details extracted from natural language queries.
    Used for parsing user queries into structured format.
    """

    course_title: Optional[str] = Field(
        None, description="Name/title of the course, if mentioned."
    )
    about_course: Optional[str] = Field(
        None, description="Description of the course content, if mentioned."
    )
    course_released_languages: Optional[List[str]] = Field(
        None, description="List of available languages for the course as codes like 'en', 'hi', 'ta'."
    )
    who_this_course_is_for: Optional[str] = Field(
        None, description="Target audience description, if mentioned."
    )