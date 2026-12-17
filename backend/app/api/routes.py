from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from typing import Dict, Any
from app.storage.local_storage import LocalStorage
from app.services.image_service import ImageService
from app.services.document_service import DocumentService

router = APIRouter()

@router.post("/process/remove-background")
async def remove_background(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    # Save the uploaded file
    input_path = await LocalStorage.save_upload_file(file)
    
    # Process the file
    try:
        output_path = ImageService.process_background_removal(input_path)
        
        # Schedule cleanup of the output file after it has been served
        background_tasks.add_task(LocalStorage.delete_file, output_path)
        
        return FileResponse(output_path, media_type="image/png")
    except Exception as e:
        LocalStorage.delete_file(input_path)
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/process/enhance")
async def enhance_image(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    input_path = await LocalStorage.save_upload_file(file)
    
    try:
        output_path = ImageService.process_enhance(input_path)
        background_tasks.add_task(LocalStorage.delete_file, output_path)
        return FileResponse(output_path, media_type="image/jpeg")
    except Exception as e:
        LocalStorage.delete_file(input_path)
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/process/restore-face")
async def restore_image(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    input_path = await LocalStorage.save_upload_file(file)
    
    try:
        output_path = ImageService.process_restore(input_path)
        background_tasks.add_task(LocalStorage.delete_file, output_path)
        return FileResponse(output_path, media_type="image/jpeg")
    except Exception as e:
        LocalStorage.delete_file(input_path)
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/process/colorise")
async def colorize_image(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    input_path = await LocalStorage.save_upload_file(file)
    
    try:
        output_path = ImageService.process_colorize(input_path)
        background_tasks.add_task(LocalStorage.delete_file, output_path)
        return FileResponse(output_path, media_type="image/jpeg")
    except Exception as e:
        LocalStorage.delete_file(input_path)
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/process/vectorize")
async def vectorize_image(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    input_path = await LocalStorage.save_upload_file(file)
    
    try:
        output_path = ImageService.process_vectorize(input_path)
        background_tasks.add_task(LocalStorage.delete_file, output_path)
        return FileResponse(output_path, media_type="image/svg+xml")
    except Exception as e:
        LocalStorage.delete_file(input_path)
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/process/pdf-to-word")
async def pdf_to_word(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="File must be a PDF")
    
    input_path = await LocalStorage.save_upload_file(file)
    
    try:
        output_path = DocumentService.process_pdf_to_word(input_path)
        background_tasks.add_task(LocalStorage.delete_file, output_path)
        # Using standardized content type for docx
        return FileResponse(output_path, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    except Exception as e:
        LocalStorage.delete_file(input_path)
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/process/pdf-to-text")
async def pdf_to_text(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="File must be a PDF")
    
    input_path = await LocalStorage.save_upload_file(file)
    
    try:
        output_path = DocumentService.process_pdf_to_text(input_path)
        background_tasks.add_task(LocalStorage.delete_file, output_path)
        return FileResponse(output_path, media_type="text/plain")
    except Exception as e:
        LocalStorage.delete_file(input_path)
        raise HTTPException(status_code=500, detail=str(e))
