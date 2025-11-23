import os
import json
import requests
from datetime import datetime
from typing import List, Dict, Optional, Any
from tavily import TavilyClient
from mistralai import Mistral
from config import Config
from bs4 import BeautifulSoup

class BlogPostMaker:
    def __init__(self, use_tavily: bool = True, use_mistral: bool = True):
        self.config = Config()
        self.use_tavily = use_tavily
        self.use_mistral = use_mistral
        
        # Initialize clients
        if use_tavily:
            self.tavily_client = TavilyClient(api_key=self.config.TAVILY_API_KEY)
        
        if use_mistral:
            self.mistral_client = Mistral(api_key=self.config.MISTRAL_API_KEY)
        
        # Ensure output directory exists
        os.makedirs(self.config.OUTPUT_DIR, exist_ok=True)
    
    def search_with_tavily(self, topic: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Search for information using Tavily API"""
        try:
            response = self.tavily_client.search(
                query=topic,
                max_results=max_results,
                include_content=True
            )
            return response.get('results', [])
        except Exception as e:
            print(f"Tavily 검색 실패: {e}")
            return []
    
    def search_with_fallback(self, topic: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Fallback search using free search engines"""
        results = []
        
        # Simple web scraping for fallback (basic implementation)
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        # Try DuckDuckGo first (less restrictive)
        try:
            url = f"https://duckduckgo.com/html/?q={topic}"
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract search results
            result_divs = soup.find_all('div', class_='result')
            for i, div in enumerate(result_divs[:max_results]):
                title_elem = div.find('a', class_='result__a')
                snippet_elem = div.find('a', class_='result__snippet')
                
                if title_elem and snippet_elem:
                    results.append({
                        'title': title_elem.get_text(),
                        'content': snippet_elem.get_text(),
                        'url': title_elem.get('href', ''),
                        'source': 'DuckDuckGo'
                    })
        except Exception as e:
            print(f"대체 검색 실패: {e}")
        
        return results
    
    def search_topic(self, topic: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Search topic using Tavily or fallback method"""
        if self.use_tavily:
            results = self.search_with_tavily(topic, max_results)
            if results:
                return results
        
        # Fallback to free search engines
        print("Tavily를 사용할 수 없어 대체 검색 엔진을 사용합니다.")
        return self.search_with_fallback(topic, max_results)
    
    def refine_with_mistral(self, topic: str, search_results: List[Dict[str, Any]]) -> str:
        """Refine search results using Mistral AI"""
        if not self.use_mistral:
            # If Mistral is disabled, just combine the content
            combined_content = f"주제: {topic}\n\n"
            for result in search_results:
                combined_content += f"제목: {result.get('title', '')}\n"
                combined_content += f"내용: {result.get('content', '')}\n\n"
            return combined_content
        
        try:
            # Prepare the content for Mistral
            content_text = ""
            for result in search_results:
                content_text += f"제목: {result.get('title', '')}\n"
                content_text += f"내용: {result.get('content', '')}\n\n"
            
            # Create refinement prompt
            prompt = f"""
다음은 '{topic}' 주제에 대한 검색 결과들입니다.

{content_text}


이 정보를 바탕으로 다음 작업을 수행해주세요:
1. 관련 없는 정보를 제거하고 핵심 내용만 추출
2. 정보를 논리적으로 정리하고 구조화
3. 한국어로 자연스럽게 작성
4. 중복된 내용은 제거

정제된 정보를 제공해주세요:
"""
            
            response = self.mistral_client.chat.complete(
                model="mistral-medium",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=2000
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"Mistral 정제 실패: {e}")
            # Fallback: just return combined content
            return f"주제: {topic}\n\n" + "\n\n".join([
                f"제목: {result.get('title', '')}\n내용: {result.get('content', '')}"
                for result in search_results
            ])
    
    def generate_blog_post(self, topic: str, refined_content: str, category: str = "일반") -> str:
        """Generate a complete blog post"""
        if not self.use_mistral:
            # Simple blog post format without AI
            blog_post = f"""# {topic}

## 소개
{topic}에 대한 내용을 정리해보았습니다.

## 본문
{refined_content}

## 결론
{topic}에 대해 알아보았습니다.

카테고리: {category}
작성일: {datetime.now().strftime('%Y-%m-%d')}
"""
            return blog_post
        
        try:
            # Use Mistral to generate blog post
            prompt = f"""
다음 정보를 바탕으로 한국어 블로그 포스트를 작성해주세요:

주제: {topic}
카테고리: {category}
정보: {refined_content}

당신은 이 주제에 대해 저명한 전문가이자 세계적으로 유명한 전문가입니다

블로그 포스트 작성 가이드라인:
1. 매력적인 제목 작성
2. 자연스러운 서론
3. 본문을 논리적으로 구조화 (서론-본론-결론)
4. 각 섹션에 적절한 소제목 사용
5. 결론에서 요약 및 마무리
6. 한국어로 자연스럽게 작성
7. 읽기 쉽게 문단 나누기
8. 감정적인 내용 제거
9. 이모티콘 제거
10. AI 다운 마무리 하지 않기
11. 실제 블로그에 작성할 내용만 남기기

마크다운 형식으로 작성해주세요.
"""
            
            response = self.mistral_client.chat.complete(
                model="mistral-medium",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=3000
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"블로그 포스트 생성 실패: {e}")
            # Fallback blog post
            return f"""# {topic}

{refined_content}

카테고리: {category}
작성일: {datetime.now().strftime('%Y-%m-%d')}
"""
    
    def save_blog_post(self, topic: str, content: str, category: str = "일반") -> str:
        """Save blog post as markdown file"""
        # Create filename: date-topic-category.md
        date_str = datetime.now().strftime('%Y%m%d')
        # Clean topic for filename (remove special characters)
        clean_topic = "".join(c for c in topic if c.isalnum() or c in (' ', '-', '_')).rstrip()
        clean_topic = clean_topic.replace(' ', '-').lower()
        clean_category = "".join(c for c in category if c.isalnum() or c in (' ', '-', '_')).rstrip()
        clean_category = clean_category.replace(' ', '-').lower()
        
        filename = f"{date_str}-{clean_topic}-{clean_category}.md"
        filepath = os.path.join(self.config.OUTPUT_DIR, filename)
        
        # Add metadata to content
        full_content = f"""---
제목: {topic}
카테고리: {category}
작성일: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
---

{content}
"""
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(full_content)
        
        return filepath
    
    def create_blog_post(self, topic: str, category: str = "일반", max_results: int = 5) -> str:
        """Complete workflow: search -> refine -> generate -> save"""
        print(f"블로그 포스트 생성 시작: {topic}")
        
        # Step 1: Search
        print("1. 정보 검색 중...")
        search_results = self.search_topic(topic, max_results)
        
        if not search_results:
            print("검색 결과를 찾을 수 없습니다.")
            return ""
        
        print(f"   {len(search_results)}개의 검색 결과를 찾았습니다.")
        
        # Step 2: Refine with Mistral
        print("2. 정보 정제 중...")
        refined_content = self.refine_with_mistral(topic, search_results)
        
        # Step 3: Generate blog post
        print("3. 블로그 포스트 생성 중...")
        blog_content = self.generate_blog_post(topic, refined_content, category)
        
        # Step 4: Save
        print("4. 파일 저장 중...")
        filepath = self.save_blog_post(topic, blog_content, category)
        
        print(f"블로그 포스트가 생성되었습니다: {filepath}")
        return filepath

def main():
    """Main function with command line interface"""
    import argparse
    
    parser = argparse.ArgumentParser(description='블로그 포스트 생성기')
    parser.add_argument('topic', help='블로그 포스트 주제')
    parser.add_argument('--category', '-c', default='일반', help='카테고리 (기본값: 일반)')
    parser.add_argument('--max-results', '-m', type=int, default=5, help='최대 검색 결과 수 (기본값: 5)')
    parser.add_argument('--no-tavily', action='store_true', help='Tavily 검색 비활성화')
    parser.add_argument('--no-mistral', action='store_true', help='Mistral AI 비활성화')
    
    args = parser.parse_args()
    
    # Create blog post maker with options
    maker = BlogPostMaker(
        use_tavily=not args.no_tavily,
        use_mistral=not args.no_mistral
    )
    
    # Generate blog post
    filepath = maker.create_blog_post(
        topic=args.topic,
        category=args.category,
        max_results=args.max_results
    )
    
    if filepath:
        print(f"\n성공! 블로그 포스트가 생성되었습니다:")
        print(f"파일: {filepath}")
    else:
        print("\n블로그 포스트 생성에 실패했습니다.")

if __name__ == "__main__":
    main()