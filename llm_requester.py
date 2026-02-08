from abc import ABC, abstractmethod
from openai import OpenAI, OpenAIError
from pydantic import BaseModel, ConfigDict
import json

class LlmRequest(BaseModel):
    model_config = ConfigDict(frozen=True) # make immutable

    target_language: str
    end_user_preference: str
    previous_page_info: str
    page_image_base64: str

class LlmResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    translation: str
    next_page_info: str

class LlmRequester(ABC):
    @abstractmethod
    def __init__(self):
        self._response_prepared = False
        self._translation_response: LlmResponse | None = None
    
    @property
    def response_prepared(self) -> bool:
        return self._response_prepared
    
    @abstractmethod
    def request_translation(self, request: LlmRequest):
        pass
        
    
    def get_translation_response(self) -> LlmResponse:
        assert self._response_prepared, "Response not prepared"
        return self._translation_response
    

class OpenAiRequester(LlmRequester):
    SYSTEM_MESSAGE = """You are a document translator. When document content is provided, you must translate it.

User messages are provided in the following format:
* `input_image`: Image format. An image file converted from one page of the document.
* `json`: JSON format. It consists of the following three fields:
  * `target_language`: Plain text. Indicates the language into which the content should be translated.
  * `end_user_preference`: Text. Additional information provided by the end user.
  * `previous_page_info`: Plain text. Contains a portion of the original text from the previous page.

Generate an `output_text` in JSON format consisting of the following fields:
* `translation`: Markdown format. Must be the translated result in the `target_language`.
* `next_page_info`: Plain text. Contains a sentence cut off at the end of the page. It must be the original text, not a translation.

Document translation is performed on a page-by-page basis. To ensure that sentences spanning two consecutive pages are translated in appropriate units, follow the procedure below when translating:
1. Perform OCR on `input_image` to extract the content to be translated. Call this `ocr_data`.
2. If any sentence at the beginning of `ocr_data` is cut off, insert the content of `previous_page_info` before the beginning of that sentence. Call the resulting data `concatenated_data`.
3. If any sentence at the end of `concatenated_data` is cut off, output the original text of that sentence to `next_page_info`. Then call the remaining portion of `concatenated_data`, excluding `next_page_info`, `translation_unit`.
4. Translate `translation_unit` into `target_language` and output the result in the `translation` field. The output must be in Markdown format.

If previous_page_info is present, it represents untranslated source text and MUST be merged with the beginning of the current page and translated as part of the same sentence. It must never appear verbatim in the translation output.
"""

    def __init__(self, api_key: str):
        super().__init__()
        self._api_key = api_key
        self._client = OpenAI(api_key=self._api_key)
    
    def request_translation(self, request: LlmRequest):
        messages = [
            {"role": "system", "content": self.SYSTEM_MESSAGE},
            {
                "role": "user",
                "content": [
                    {
                        "type": "input_image", 
                        "image_url": f"data:image/png;base64,{request.page_image_base64}"
                    },
                    {
                        "type": "input_text", 
                        "text": json.dumps({
                            "target_language": request.target_language,
                            "end_user_preference": request.end_user_preference,
                            "previous_page_info": request.previous_page_info
                        })
                    }
                ]
            }
        ]

        self._response_prepared = False
        response = None

        print("trying request to OpenAI...")

        try:
            response = self._client.responses.parse(
                model="gpt-5-mini",
                input=messages,
                text_format=LlmResponse
            )
        except OpenAIError as e:
            print(f"OpenAI API error: {e}")
        
        if response is not None:
            if response.status == "completed":
                self._translation_response = LlmResponse.model_validate_json(response.output_text)
                self._response_prepared = True
                print("response prepared successfully.")
            else:
                print(f"Unexpected response status: {response.status}")
                if response.status == "incomplete":
                    print(f"Partial output: {response.output_text}")
                
                


        