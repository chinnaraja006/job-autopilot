from fastapi import APIRouter, HTTPException
from fastapi import UploadFile,File
from io import BytesIO
import pdfplumber
from docx import Document
from agents.matcher import extract_skills_from_resume
import state
router = APIRouter()
@router.post("/upload-resume")
async def upload_resume(file: UploadFile=File(...)):
    contents = await file.read()
    filename = file.filename.lower()
    text =""
    if filename.endswith(".docx"):
        doc = Document(BytesIO(contents))
        for para in doc.paragraphs:
            text += para.text +"\n"
    
    elif filename.endswith(".pdf"):
        with pdfplumber.open(BytesIO(contents)) as pdf :
            for page in pdf.pages:
                page_text =page.extract_text()
                if page_text:
                    text += page_text +"\n"
    else:
        raise HTTPException(
            status_code=400,
            detail="Unsupported File Type"

        )
    
    if not text.strip():
        raise HTTPException(
            status_code=422,
            detail="No text could be extracted from the file"
            )
    candidate_skills = extract_skills_from_resume(text)
    updated_profile = state.set_candidate_skills(candidate_skills)
    return {
        "filename": file.filename,
        "extracted_text":text,
        "extracted_skills":candidate_skills,
        "active_candidate_profile": updated_profile
        }

