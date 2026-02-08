import fitz
import pymupdf4llm
from image import Image

# [impl->req~page-translation~1]
class Pdf:
    DPI = 150
    def __init__(self, file_path):
        self.pdf_data = fitz.open(file_path)
    
    # return the base64 encoded image of the specified page number (1-indexed)
    def get_image_of_page(self, page_number) -> Image:
        assert 1 <= page_number <= self.pdf_data.page_count, "Page number out of range"

        page_index = page_number - 1
        pix = self.pdf_data[page_index].get_pixmap(dpi=self.DPI)
        img_bytes = pix.tobytes("png")
        return Image(img_bytes)

    """
    def save_page(self, page_number, save_file_path):
        new_doc = fitz.open()
        new_doc.insert_pdf(
            self.pdf_data,
            from_page=page_number,
            to_page=page_number
        )

        new_doc.save(save_file_path)
        new_doc.close()
    
    def save_markdown(self, page_number, save_file_path):
        new_doc = fitz.open()
        new_doc.insert_pdf(
            self.pdf_data,
            from_page=page_number,
            to_page=page_number
        )

        md_text = pymupdf4llm.to_markdown(new_doc)

        with open(save_file_path, 'w', encoding="utf-8") as f:
            f.write(md_text)

        new_doc.close()
    """
