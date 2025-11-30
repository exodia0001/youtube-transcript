from fastapi import FastAPI
from youtube_transcript_api import YouTubeTranscriptApi
import re


def check_valid_youtube_video(url:str)->bool:
    pattern =  r'^https://www.youtube.com/watch\?v=.{11}\?*.*'

    match = re.match(pattern,url)
    
    if match:
        return True
    else:
        return False

def get_video_id(url:str)->str | None:

    if not check_valid_youtube_video(url):
        return None

    search_obj = re.search(r'v=.{11}',url)

    found = search_obj.group()

    video_id = found.split("=")[1]

    return video_id
    
def get_transcript(video_id:str,language:str = None)->str:
    transcript_text = ""
    ytt_api = YouTubeTranscriptApi()
    try:
        if language:
            languages_inp = [language.lower(),"en"]
            fetched_transcript = ytt_api.fetch(video_id,languages=languages_inp)
        else:    
            fetched_transcript = ytt_api.fetch(video_id)
        for snippet in fetched_transcript:
            transcript_text += f"{snippet.text}\n"
        return transcript_text
    except Exception as e:
        print("e")
        return None

app = FastAPI()

@app.get("/")
def hello():
    return {"message":"hello"}

@app.get("/get-transcript/")
async def trans(video_url:str,transcript_lang:str | None = None):
    video_id = get_video_id(video_url)

    if not video_id:
        return {"message":"Enter a valid youtube video url"}

    transcript_text = get_transcript(video_id,transcript_lang)

    if transcript_text is None:
        return {"message":"Could not fetch transcript"}
    
    return {"transcript":transcript_text}
