# Pokémon Image Collector (Generations 4–8)

포켓몬 4~8세대 관련 이미지 페이지를 탐색하고 이미지를 내려받아 ZIP 파일로 정리하는 Python 프로젝트입니다.

## 주요 기능
- 지정한 포켓몬 이미지 페이지 접속
- 페이지 내 하위 HTML 링크와 이미지 태그 탐색
- 이미지 URL 중복 제거 및 파일명 정리
- 이미지 다운로드 후 임시 폴더에 저장
- 수집한 이미지를 `pokemon_gen4_to_8.zip`으로 압축

## 사용 기술
- Python 3
- requests
- beautifulsoup4
- os, re, time, zipfile (Python 표준 라이브러리)

## 실행 방법
1. 패키지를 설치합니다.
   ```bash
   pip install -r requirements.txt
   ```
2. 스크립트를 실행합니다.
   ```bash
   python pokemon_image_collector.py
   ```
3. 이미지가 정상적으로 수집되면 실행 위치에 `pokemon_gen4_to_8.zip` 파일이 생성됩니다.

## 파일 구성
- `pokemon_image_collector.py`: 이미지 수집 및 ZIP 압축 코드
- `requirements.txt`: 외부 패키지 목록
- `betts`: 최초 업로드한 원본 코드 파일

## 유의사항
- 사이트의 HTML 구조나 접근 정책이 변경되면 코드 수정이 필요할 수 있습니다.
- 이 코드는 HTML에 포함된 링크와 이미지 태그를 분석하므로 JavaScript로 동적 생성되는 이미지까지 수집한다고 보장하지 않습니다.
- 이미지 사용 전 원본 사이트의 저작권 및 이용 조건을 확인하세요.

## 원본 작업
[Gist](https://gist.github.com/kom015navercom-hue/ed2bd1003be4b492a7348040f5aa58c4)
