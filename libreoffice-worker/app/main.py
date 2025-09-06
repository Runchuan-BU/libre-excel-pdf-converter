#!/usr/bin/env python3
"""
Simple LibreOffice Excel to PDF conversion API
"""

import os
import tempfile
import traceback
from io import BytesIO
from pathlib import Path
from typing import Optional

import uvicorn
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import Response
from starlette.responses import StreamingResponse

from .uno_converter import LibreOfficeConverter

app = FastAPI(title="LibreOffice Excel to PDF Converter", version="1.0.0")

# Initialize converter
converter = LibreOfficeConverter(uno_port=int(os.getenv("UNOPORT", "2002")))

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        is_healthy = await converter.check_connection()
        if is_healthy:
            return {"status": "healthy", "service": "libreoffice-worker"}
        else:
            raise HTTPException(status_code=503, detail="LibreOffice UNO service not available")
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Health check failed: {str(e)}")

@app.post("/convert/excel-to-pdf")
async def convert_excel_to_pdf(
    file: UploadFile = File(..., description="Excel file to convert")
):
    """
    Convert uploaded Excel file to PDF
    
    Args:
        file: Excel file (.xlsx, .xls)
        
    Returns:
        PDF file as streaming response
    """
    
    # Validate file type
    if not file.filename.lower().endswith(('.xlsx', '.xls')):
        raise HTTPException(
            status_code=400, 
            detail="Invalid file type. Only .xlsx and .xls files are supported."
        )
    
    temp_input = None
    temp_output = None
    
    try:
        # Read uploaded file
        file_content = await file.read()
        
        # Create temporary files
        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as temp_input:
            temp_input.write(file_content)
            temp_input_path = temp_input.name
            
        temp_output_path = temp_input_path.replace('.xlsx', '.pdf')
        
        # Convert using LibreOffice UNO
        print(f"Starting conversion of {file.filename} ({len(file_content)} bytes)")
        success = await converter.convert_to_pdf(temp_input_path, temp_output_path)
        
        if not success:
            raise HTTPException(
                status_code=500,
                detail=f"Conversion failed for file {file.filename}. The file may contain complex elements that caused LibreOffice to crash."
            )
        
        # Read PDF file
        with open(temp_output_path, 'rb') as pdf_file:
            pdf_content = pdf_file.read()
        
        # Generate output filename
        base_name = Path(file.filename).stem
        pdf_filename = f"{base_name}.pdf"
        
        # Return PDF as streaming response
        return StreamingResponse(
            BytesIO(pdf_content),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={pdf_filename}"}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Conversion error: {traceback.format_exc()}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error during conversion: {str(e)}"
        )
    
    finally:
        # Cleanup temporary files
        try:
            if temp_input_path and os.path.exists(temp_input_path):
                os.unlink(temp_input_path)
            if temp_output_path and os.path.exists(temp_output_path):
                os.unlink(temp_output_path)
        except Exception as cleanup_error:
            print(f"Cleanup error: {cleanup_error}")

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "LibreOffice Excel to PDF Converter",
        "endpoints": {
            "health": "/health",
            "convert": "/convert/excel-to-pdf",
            "docs": "/docs"
        }
    }

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8080,
        reload=False
    )
