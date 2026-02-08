import base64

class Image:
    def __init__(self, png_byte: bytes):
        self._png_byte = png_byte
    
    def to_base64(self) -> str:
        return base64.b64encode(self._png_byte).decode('utf-8')

    def store_to_file(self, file_path: str):
        with open(file_path, 'wb') as f:
            f.write(self._png_byte)