import os
import fitz  # PyMuPDF
from pdf2docx import Converter

class DocumentService:
    @staticmethod
    def process_pdf_to_word(input_path: str) -> str:
        """
        Converts a PDF file to a Word (.docx) document preserving layout and images.
        """
        output_path = f"{os.path.splitext(input_path)[0]}.docx"
        
        cv = Converter(input_path)
        # Convert all pages
        cv.convert(output_path, start=0, end=None)
        cv.close()
        
        return output_path

    @staticmethod
    def process_pdf_to_text(input_path: str) -> str:
        """
        Extracts raw text from a PDF file.
        """
        output_path = f"{os.path.splitext(input_path)[0]}.txt"
        
        doc = fitz.open(input_path)
        text_content = ""
        for page in doc:
            text_content += page.get_text() + "\n\n"
        doc.close()
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(text_content)
            
        return output_path
