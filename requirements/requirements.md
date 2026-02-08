# Goals

pdf-translator는 다음 상황을 해결하기 위해 개발되었다.

1. 현재 대다수의 LLM은 1~2 페이지 정도의 pdf 파일을 번역하는 데에는 뛰어나지만, 대용량의 pdf 파일 번역 시 내용을 누락하거나 없는 내용을 추가하는 현상이 심각함.
1. pdf 파일을 특정 단위로 나눈 뒤 LLM으로 번역할 시, 각 단위가 끊어져 있어 보기 불편함.
1. pdf 파일을 사용자가 직접 나누어야 하는 것은 매우 불편함.


## pdf 분할
`goal~pdf-split~1`

사용자는 pdf를 분할하는 부담을 질 필요가 없어야 한다.

Needs: req

## 내용 보존 
`goal~preserve-content~1`

번역 결과, pdf의 내용이 누락되거나 없는 내용이 추가되는 것을 최대한 줄여야 한다.

Needs: req

## 가독성
`goal~readability~1`

번역 결과는 가독성이 좋아야 한다.

Needs: req


# System Requirements

## PDF 전문 번역
`req~total-translation~1`

시스템은 PDF 파일 전체가 주어졌을 때, 이를 번역된 하나의 .md 파일로 출력한다.

Covers:
- goal~pdf-split~1
- goal~readability~1

Needs: impl

## PDF 정보 입력

`req~pdf-info-user-input~1`

시스템은 사용자로부터 PDF 파일에 대한 설명을 입력받을 수 있다.

Rationale: 해당 정보를 LLM에 제공함으로써 번역의 정확성을 높일 수 있다.

Covers:
- goal~preserve-content~1

Needs: impl

## LLM에 주어지는 정보

시스템이 각 요청 당 LLM에 제공하는 정보는 다음과 같다.

### PDF 전체 정보
`req~pdf-global-info~1`

시스템은 LLM에 요청 시 PDF 파일에 대한 전체적인 정보를 제공한다.

Covers:
- goal~preserve-content~1

Depends: 
- req~pdf-info-user-input~1

Needs: impl

### 페이지 단위 번역
`req~page-translation~1`

시스템은 LLM에 요청 시 PDF의 한 페이지의 내용을 전달한다. 해당 PDF 페이지는 이미지 형식으로 전달된다.

Covers:
- goal~pdf-split~1
- goal~preserve-content~1

Needs: impl

### 이전 페이지 정보
`req~previous-page-info~1`

만약 pdf의 N번째 페이지와 N+1 번째 페이지 둘 다에 걸쳐 있는 하나의 문장이 존재한다면, 시스템은 N번째 페이지에서의 해당 문장 내용을, N+1 번째 페이지를 번역할 때 LLM에 함께 제공한다. 이를 previous_page_info 라고 하자.

Covers:
- goal~preserve-content~1

Needs: impl

## LLM 응답

시스템은 LLM이 다음과 같은 응답을 생성하도록 한다.

### 페이지 단위 번역 응답
`req~page-translation-response~1`

시스템은 LLM이 각 페이지 단위 번역 요청에 대해, 해당 페이지의 번역된 내용을 마크다운 형식으로 응답하도록 한다.

Covers:
- goal~readability~1

Needs: impl

### 다음 페이지 정보
`req~next-page-info~1`

만약 pdf의 N번째 페이지와 N+1 번째 페이지 둘 다에 걸쳐 있는 하나의 문장이 존재한다면, 해당 문장은 N번째 페이지의 번역 결과에 포함되지 않는다. 해당 문장 중 N번째 페이지에 해당하는 부분은 번역되지 않은 원문 그대로 텍스트 형식으로 응답된다. 이 정보를 next_page_info 라고 하자.

Rationale: 해당 응답 결과는 N+1 번째 페이지를 번역할 때 previous_page_info로 LLM에 제공되어, 문장의 연속성을 유지하는 데 사용된다.

Covers:
- goal~preserve-content~1

Needs: impl

## 번역 결과 병합
`req~translation-result-merging~1`

시스템은 각 페이지 단위 번역 결과를 병합하여 하나의 .md 파일로 생성한다.

Covers:
- goal~readability~1

Needs: impl