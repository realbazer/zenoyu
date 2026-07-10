import re

from pydantic import BaseModel, field_validator

YOUTUBE_REGEX = r'(https?://)?(www\.)?(youtube\.com/watch\?v=|youtu\.be/|youtube\.com/embed/|youtube\.com/shorts/)([^&=%\?]{11})'

class VideoCreateRequest(BaseModel):
    url: str

    @field_validator('url')
    @classmethod
    def validate_youtube_url(cls, value: str) -> str:
        match = re.match(YOUTUBE_REGEX, value)
        if not match:
            raise ValueError(
                'Wrong Youtube link format.'
            )
        return value
