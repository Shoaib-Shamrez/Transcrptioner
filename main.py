import whisper
import os
import shutil
from fastapi import FastAPI, UploadFile, File
from pathlib import Path

app = FastAPI()
model = whisper.load_model("base")

@app.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):

    
    if not file.filename.endswith(('.mp3', '.wav', '.m4a', '.aac','.flac','.wma','.opus')):
        return {"error": "Unsupported format"}
    name = Path(file.filename).name
    print("here is the name", name)
    temp_file = f"input_{name}"
    print("here is hte tempfile", temp_file)
    with open(temp_file, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        result = model.transcribe(temp_file)
        
        segments = []
        for seg in result["segments"]:
            timestamps = {
                "start": seg["start"],
                "end": seg["end"],
                "text": seg["text"]
            }
            segments.append(timestamps)
        if os.path.exists(temp_file):
            os.remove(temp_file)

        return {
            "Trancription text": result["text"],
            "segments": segments
        }

    except Exception as e:
        print("Something went wrong with the AI:")
        print(e)

        if os.path.exists(temp_file):
            os.remove(temp_file)

        return {"error": "The AI could not read the file. Please try again."}
    
if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(app, host="0.0.0.0", port=4000)