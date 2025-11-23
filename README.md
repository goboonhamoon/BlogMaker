# 블로그 포스트 생성기 (BlogPostMaker)

일관된 톤으로 블로그 포스트를 자동으로 생성하는 Python 프로젝트입니다.

## 기능

1. **Tavily 검색**: 주제에 대한 정보를 검색
2. **Mistral AI 정제**: 검색 결과를 정제하고 구조화
3. **블로그 포스트 생성**: 정제된 정보를 바탕으로 블로그 포스트 작성
4. **마크다운 저장**: 날짜-주제-카테고리 형식으로 파일 저장
5. **옵션 제어**: 각 기능을 개별적으로 활성화/비활성화 가능

## 설치 및 설정

### 1. 의존성 설치
`ash
pip install -r requirements.txt
`

### 2. 환경 변수 설정 (.env 파일 생성)
`ash
# .env 파일에 다음 내용을 추가
MISTRAL_API_KEY=your_mistral_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
`

### 3. API 키 정보
- **Mistral API Key**: N
- **Tavily API Key**: t

## 사용법

### 기본 사용법
`ash
python blog_maker.py "블로그 주제"
`

### 고급 옵션들
`ash
# 카테고리 지정
python blog_maker.py "인공지능의 미래" --category "기술"

# 검색 결과 수 지정
python blog_maker.py "파이썬 프로그래밍" --max-results 10

# Tavily 검색 비활성화 (대체 검색 엔진 사용)
python blog_maker.py "웹 개발 트렌드" --no-tavily

# Mistral AI 비활성화 (간단한 텍스트 조합만)
python blog_maker.py "데이터 분석" --no-mistral

# 여러 옵션 조합
python blog_maker.py "머신러닝 기초" --category "교육" --max-results 8 --no-tavily
`

## 파일 구조

`
BlogPostMaker/
 blog_maker.py          # 메인 프로그램
 config.py              # 설정 파일
 requirements.txt       # 의존성 목록
 .env                   # 환경 변수 (선택사항)
 output/                # 생성된 블로그 포스트 저장 디렉토리
 README.md              # 이 파일
`

## 생성되는 파일 형식

블로그 포스트는 다음 형식으로 저장됩니다:
- 파일명: YYYYMMDD-topic-category.md
- 예시: 20250101-인공지능-기술.md

## 기능별 작동 방식

### 1. 검색 단계
- 기본적으로 Tavily API를 사용하여 검색
- Tavily 사용량 초과 시 자동으로 DuckDuckGo 등 무료 검색 엔진으로 전환

### 2. 정제 단계
- Mistral AI를 사용하여 검색 결과를 정제
- 관련 없는 정보 제거, 중복 내용 제거, 논리적 구조화

### 3. 생성 단계
- 정제된 정보를 바탕으로 완전한 블로그 포스트 생성
- 마크다운 형식으로 작성
- 한국어로 자연스러운 문체 사용

### 4. 저장 단계
- output 디렉토리에 마크다운 파일로 저장
- 파일명에 날짜, 주제, 카테고리 정보 포함

## 옵션 설명

| 옵션 | 설명 | 기본값 |
|------|------|--------|
| --category, -c | 블로그 포스트 카테고리 | 일반 |
| --max-results, -m | 최대 검색 결과 수 | 5 |
| --no-tavily | Tavily 검색 비활성화 | False |
| --no-mistral | Mistral AI 비활성화 | False |

## 예시 실행 결과

`ash
$ python blog_maker.py "ChatGPT 사용법" --category "AI"

블로그 포스트 생성 시작: ChatGPT 사용법
1. 정보 검색 중...
   5개의 검색 결과를 찾았습니다.
2. 정보 정제 중...
3. 블로그 포스트 생성 중...
4. 파일 저장 중...
블로그 포스트가 생성되었습니다: output/20250101-chatgpt-사용법-ai.md

성공! 블로그 포스트가 생성되었습니다:
파일: output/20250101-chatgpt-사용법-ai.md
`

## 트러블슈팅

### Tavily API 사용량 초과
프로그램이 자동으로 무료 검색 엔진으로 전환합니다:
`ash
Tavily를 사용할 수 없어 대체 검색 엔진을 사용합니다.
`

### Mistral API 오류
Mistral 기능을 비활성화하고 실행:
`ash
python blog_maker.py "주제" --no-mistral
`

### 네트워크 연결 문제
기본적인 텍스트 조합만으로 실행:
`ash
python blog_maker.py "주제" --no-tavily --no-mistral
`

## 개발자 정보

이 프로젝트는 Python으로 개발되었으며, 다음 라이브러리를 사용합니다:
- tavily-python: 검색 API
- mistralai: AI 텍스트 처리
- requests: HTTP 요청
- beautifulsoup4: HTML 파싱
- python-dotenv: 환경 변수 관리
