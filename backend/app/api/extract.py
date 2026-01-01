from fastapi import APIRouter, UploadFile, HTTPException
from services.ollama_service import run_ollama
from services.json_parser import extract_json
from utils.file_utils import save_json
from utils.excel_utils import json_to_excel



#Its caled from main , our api end point will also have /extract in it
router = APIRouter(prefix="/extract", tags=["OCR"])

@router.post("/")
async def extract_text(file: UploadFile, model: str = "gemma3:4b"):
    try:
        image_bytes = await file.read()
        if not image_bytes:
            raise HTTPException(status_code=400,detail="Empty file")
        
        
        llm_output = run_ollama(image_bytes, model)
        json_data = extract_json(llm_output)
        response = {"raw_text": llm_output}



        if json_data:
            json_path = save_json(json_data)
            excel_path = json_to_excel(json_data)

            response.update({
                "json": json_data,
                "json_path": json_path,
                "excel_path": excel_path
            })

        else:
            response["warning"] = "No valid JSON found"

        return response

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


