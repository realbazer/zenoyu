import sys
import os
from dotenv import load_dotenv


project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

env_path = os.path.join(project_root, '.env')
load_dotenv(dotenv_path=env_path)

from mcp.server.fastmcp import FastMCP
from src.database.session import SessionLocal
from src.database.models import Video

mcp = FastMCP("Zenoyu YouTube Analyzer")

@mcp.tool()
def list_analyzed_videos() -> str:
    db = SessionLocal()
    try:
        videos = db.query(Video).filter(Video.status == "COMPLETED").all()

        if not videos:
            return "There are currently no successfully analyzed videos in the database."

        result = "List of analyzed videos (YouTube IDs):\n"
        for v in videos:
            result += f"- {v.youtube_id}\n"
        return result
    finally:
        db.close()

@mcp.tool()
def get_video_summary(youtube_id: str) -> str:
    db = SessionLocal()
    try:
        video = db.query(Video).filter(Video.youtube_id == youtube_id).first()

        if not video:
            return f"The video with ID '{youtube_id}' was not found in the database."

        if video.status != "COMPLETED":
            return f"The video '{youtube_id}' was found, but its status is: {video.status}. The analysis is not yet complete."

        return f"Video summary for {youtube_id}:\n\n{video.global_summary}"
    finally:
        db.close()

if __name__ == "__main__":
    print("Starting the Zenoyu MCP server...", file=sys.stderr, flush=True)
    mcp.run(transport='stdio')
