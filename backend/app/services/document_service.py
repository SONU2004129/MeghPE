import os
from contextlib import closing

import fitz
from pdf2docx import Converter

from app.storage.local_storage import LocalStorage


class DocumentService:
    @staticmethod
    def process_pdf_to_word(input_path: str) -> str:
        output_path = f"{os.path.splitext(input_path)[0]}.docx"
        try:
            with closing(Converter(input_path)) as converter:
                converter.convert(output_path, start=0, end=None)
            return output_path
        except Exception:
            LocalStorage.delete_file(output_path)
            raise
        finally:
            LocalStorage.delete_file(input_path)

    @staticmethod
    def process_pdf_to_text(input_path: str) -> str:
        output_path = f"{os.path.splitext(input_path)[0]}.txt"
        try:
            with fitz.open(input_path) as doc, open(output_path, "w", encoding="utf-8") as output:
                for page in doc:
                    output.write(page.get_text() + "\n\n")
            return output_path
        except Exception:
            LocalStorage.delete_file(output_path)
            raise
        finally:
            LocalStorage.delete_file(input_path)
