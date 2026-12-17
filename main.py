import os, json, secrets
from io import BytesIO
from fastapi import FastAPI, UploadFile, File, Form, Header, HTTPException
from fastapi.responses import StreamingResponse
from pptx import Presentation

app = FastAPI(title="Studio PPTX Filler")
API_TOKEN = os.getenv("API_TOKEN", "")

def auth(token):
    if not API_TOKEN:
        raise HTTPException(503, "API_TOKEN is not configured")
    if not token or not secrets.compare_digest(token, API_TOKEN):
        raise HTTPException(401, "Invalid API token")

def replace_shape(shape, mapping):
    if getattr(shape, "has_text_frame", False):
        for p in shape.text_frame.paragraphs:
            for run in p.runs:
                for k, v in mapping.items():
                    run.text = run.text.replace("{{"+k+"}}", str(v))
    if getattr(shape, "has_table", False):
        for row in shape.table.rows:
            for cell in row.cells:
                for p in cell.text_frame.paragraphs:
                    for run in p.runs:
                        for k, v in mapping.items():
                            run.text = run.text.replace("{{"+k+"}}", str(v))

def mapping_from(data):
    mapping = {}
    for k in ("topic","lesson_topic","grade","grade_level","subject","language",
              "lesson_title","learning_objectives","teacher_notes"):
        if k in data:
            val = data[k]
            mapping[k] = json.dumps(val, ensure_ascii=False) if isinstance(val,(list,dict)) else val
    for k,v in data.get("placeholders",{}).items():
        mapping[str(k)] = json.dumps(v, ensure_ascii=False) if isinstance(v,(list,dict)) else v
    for i, slide in enumerate(data.get("slides",[]),1):
        if isinstance(slide,dict):
            mapping[f"slide_{i}_title"] = slide.get("title","")
            body = slide.get("body",slide.get("content",""))
            mapping[f"slide_{i}_body"] = "\\n".join(map(str,body)) if isinstance(body,list) else body
            mapping[f"slide_{i}_notes"] = slide.get("notes","")
    return mapping

@app.get("/")
def health():
    return {"ok": True, "service": "Studio PPTX Filler"}

@app.post("/fill")
async def fill(template: UploadFile = File(...),
               lesson_json: str = Form(...),
               output_filename: str = Form("generated-lesson.pptx"),
               x_api_key: str = Header(default="", alias="x-api-key")):
    auth(x_api_key)
    if not template.filename.lower().endswith((".pptx",".potx")):
        raise HTTPException(400,"Upload a PPTX or POTX template")
    try:
        data=json.loads(lesson_json)
        if not isinstance(data,dict): raise ValueError("JSON root must be an object")
        prs=Presentation(BytesIO(await template.read()))
    except Exception as e:
        raise HTTPException(400,f"Invalid template or lesson_json: {e}")
    mapping=mapping_from(data)
    for slide in prs.slides:
        for shape in slide.shapes:
            replace_shape(shape,mapping)
    out=BytesIO(); prs.save(out); out.seek(0)
    name=os.path.basename(output_filename or "generated-lesson.pptx")
    if not name.lower().endswith(".pptx"): name += ".pptx"
    return StreamingResponse(out,media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        headers={"Content-Disposition":f'attachment; filename="{name}"'})
