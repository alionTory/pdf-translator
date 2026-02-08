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
    SYSTEM_MESSAGE = """You are a document translator. When document content is provided, you must translate it into the `target_language`.

User messages are provided in the following format:
* `input_image`: An image file converted from one page of the document.
* `json`: A JSON object consisting of the following three fields:
  * `target_language`: Indicates the language into which the content should be translated.
  * `end_user_preference`: Additional information provided by the end user.
  * `previous_page_info`: Information carried over from the previous page.

Generate an `output_text` in JSON format consisting of the following fields:
* `translation`: The translated result of the content in `input_image`.
* `next_page_info`: Information to be passed as `previous_page_info` when translating the next page.

Document translation is performed on a page-by-page basis. The image of the N-th page of the document will be provided as `input_image`. Based on this image, translate the N-th page into the `target_language`, and output the translated result in **Markdown** format in the `translation` field. The `end_user_preference` contains details such as the end user’s specific requests and information about the document’s title, author, and subject matter, so refer to it when translating.

If a sentence at the end of the page is cut off midway — that is, a sentence spans across page N and page N+1 — this sentence must **not** be included in the translation result for page N. Instead, output the **original text** of that sentence as plain text in the `next_page_info` field.

If a sentence at the beginning of the page is cut off midway — that is, a sentence spans across page N−1 and page N — check whether `previous_page_info` exists. If `previous_page_info` exists, connect it with the cut-off sentence at the beginning of the page, and output the translated result that combines `previous_page_info` and `input_image` in the `translation` field.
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
                
                


        