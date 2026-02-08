from pdf import Pdf
from llm_requester import OpenAiRequester, LlmRequest, LlmResponse
import os

OPEN_AI_API_KEY = os.getenv("OPEN_AI_API_KEY")

class Translator:
    REQUEST_RETRY_LIMIT = 3

    def __init__(self, pdf: Pdf, target_language: str):
        self._pdf = pdf
        self._target_language = target_language
        self._end_user_preference = ""
        self._previous_page_info = ""
        self._next_page_number = None
        self._previous_page_error = False
        self._llm_requester = OpenAiRequester(OPEN_AI_API_KEY)
        self._translated_result: str = ""
    
    @property
    def previous_page_error(self) -> bool:
        return self._previous_page_error

    @property
    def translated_result(self) -> str:
        return self._translated_result

    @property
    def next_page_number(self) -> int:
        return self._next_page_number

    def set_end_user_preference(self, info: str):
        self._end_user_preference = info
    
    """
    ensures
        next_page_number() == page_number  # 번역을 시작할 페이지를 설정합니다.
        translated_result() == ""  # 기존 번역 결과는 삭제됩니다.
        not previous_page_error()  # 기존 에러 기록이 삭제됩니다.

    이전 페이지로부터 끊긴 문장 원문을 previous_page_info에 전달하면, 이후 translate_next_page 실행 시 해당 문장을 포함하여 번역합니다.
    """
    def start_translation_from(self, page_number: int, previous_page_info: str = ""):
        self._next_page_number = page_number
        self._previous_page_info = previous_page_info
        self._translated_result = ""
        self._previous_page_error = False
    
    """
    문서의 next_page_number() 부분을 번역하여, 번역 결과를 기존 translated_result() 뒤에 append 합니다.
    번역 도중 에러가 발생하면 previous_page_error 가 True가 됩니다.

    ensures
        (not self.previous_page_error) and (self._next_page_number increased by 1)  # 에러가 발생하지 않으면 다음 번역할 페이지가 증가
            or self.previous_page_error
    """
    def translate_next_page(self):
        # requires
        assert not self.previous_page_error


        page_image = self._pdf.get_image_of_page(self._next_page_number)
        page_image_base64 = page_image.to_base64()

        llm_request = LlmRequest(
            page_image_base64=page_image_base64,
            target_language=self._target_language,
            end_user_preference=self._end_user_preference,
            previous_page_info=self._previous_page_info
        )

        for attempt in range(self.REQUEST_RETRY_LIMIT):
            self._llm_requester.request_translation(llm_request)
            if self._llm_requester.response_prepared:
                break
        
        if self._llm_requester.response_prepared:
            llm_response = self._llm_requester.get_translation_response()

            self._translated_result += llm_response.translation + "\n"
            self._previous_page_info = llm_response.next_page_info

            self._next_page_number += 1
            self._previous_page_error = False
        else:
            print("page translation failed")
            self._previous_page_error = True
        

