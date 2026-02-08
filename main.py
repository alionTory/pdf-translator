from dotenv import load_dotenv
from pdf import Pdf
from translator import Translator
from latex_convert import convert_to_upnote_style
import glob
import markdown

load_dotenv()

OUTPUT_FILE_NAME = "output"
START_PAGE = 551
END_PAGE = 551
END_USER_PREFERENCE = "Object Oriented Software Construction 2 by Bertrand Meyer. Chapter 15 - Multiple Inheritance"
TARGET_LANGUAGE = "한국어"
PREVIOUS_PAGE_INFO = "So it is not a matter for beginners, if only because it seems to create conflicts (what about a feature name or subscribe_to_health_plan which TEACHING_ASSISTANT inherits"

pdf_files = glob.glob("*.pdf")
pdf_to_translate = Pdf(pdf_files[0])

translator = Translator(pdf_to_translate, TARGET_LANGUAGE)
translator.set_end_user_preference(END_USER_PREFERENCE)

translator.start_translation_from(START_PAGE, PREVIOUS_PAGE_INFO)
error = False
for page in range(START_PAGE, END_PAGE+1):
    print(f"Start translating page {page}...")
    translator.translate_next_page()
    if translator.previous_page_error:
        error = True
        break
    # debug
    with open(f"debug/page{page}.md", 'w', encoding="utf-8") as f:
        f.write(translator.translated_result)
    with open(f"debug/page{page}-next-info.txt", 'w', encoding="utf-8") as f:
        f.write(translator._previous_page_info)

if error:
    print("An error occurred during translation.")

with open(OUTPUT_FILE_NAME + ".md", 'w', encoding="utf-8") as f:
    f.write(translator.translated_result)

translated_result_upnote = convert_to_upnote_style(translator.translated_result)
with open(OUTPUT_FILE_NAME + "_upnote.md", 'w', encoding="utf-8") as f:
    f.write(translated_result_upnote)
