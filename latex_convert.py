import re
from pathlib import Path

FENCED_CODE_RE = re.compile(r"```.*?```", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`]*`")  # 단순형(백틱 중첩은 미지원)

# 변환 대상(코드 제외 영역)에서만 수행할 정규식
BRACKET_BLOCK_RE = re.compile(r"\\\[(.*?)\\\]", re.DOTALL)   # \[ ... \]
BRACKET_INLINE_RE = re.compile(r"\\\((.*?)\\\)", re.DOTALL)  # \( ... \)

def _process_latex_inner(s: str) -> str:
    # LaTeX 수식 내부의 \ -> \\ 로 변환
    s = s.replace("\\", "\\\\")

    # 줄바꿈 제거
    return s.replace("\n", " ").strip()

def _replace_newlines_to_br_space(s: str) -> str:
    return s.replace("\n\n", "\n\n<br>\n\n")

def _transform_text_segment(seg: str) -> str:
    # \[...\] -> $$...$$
    def block_repl(m):
        inner = _process_latex_inner(m.group(1))
        return f"$$\n{inner}\n$$"

    # \(...\) -> $$...$$
    def inline_repl(m):
        inner = _process_latex_inner(m.group(1))
        return f"$${inner}$$"

    seg = BRACKET_BLOCK_RE.sub(block_repl, seg)
    seg = BRACKET_INLINE_RE.sub(inline_repl, seg)
    return seg

def convert_to_upnote_style(md: str) -> str:
    # 1) fenced code blocks 보호
    fenced = []
    def _stash_fenced(m):
        fenced.append(m.group(0))
        return f"@@FENCED{len(fenced)-1}@@"
    md2 = FENCED_CODE_RE.sub(_stash_fenced, md)

    # 2) inline code 보호
    inline = []
    def _stash_inline(m):
        inline.append(m.group(0))
        return f"@@INLINE{len(inline)-1}@@"
    md3 = INLINE_CODE_RE.sub(_stash_inline, md2)

    # 3) 변환 수행
    md4 = _transform_text_segment(md3)
    md5 = _replace_newlines_to_br_space(md4)

    # 4) inline code 복원
    for i, s in enumerate(inline):
        md5 = md5.replace(f"@@INLINE{i}@@", s)

    # 5) fenced code 복원
    for i, s in enumerate(fenced):
        md5 = md5.replace(f"@@FENCED{i}@@", s)

    return md5

