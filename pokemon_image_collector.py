# Install dependencies with: pip install -r requirements.txt

import os
import re
import time
import zipfile
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://www.morningkids.net/pokemon/coloring-pages-pokemon-ko-2.html"
OUTPUT_ZIP = "pokemon_gen4_to_8.zip"
TEMP_DIR = "pokemon_temp"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def download_gen4_to_8():
    os.makedirs(TEMP_DIR, exist_ok=True)
    session = requests.Session()
    session.headers.update(HEADERS)

    print("1단계: 메인 페이지 구조 분석 중...")
    res = session.get(BASE_URL)
    res.encoding = res.apparent_encoding
    soup = BeautifulSoup(res.text, "html.parser")

    # 1. 메인 페이지에 있는 모든 링크(a)와 이미지(img) 확인
    target_gens = ["4세대", "5세대", "6세대", "7세대", "8세대"]
    sub_pages = []
    direct_images = []

    # 링크 텍스트나 주소에 세대/포켓몬 관련 키워드가 있는 하위 페이지 수집
    for a in soup.find_all("a", href=True):
        href = urljoin(BASE_URL, a["href"])
        text = a.get_text(strip=True)
        title = a.get("title", "")
        combined = f"{text} {title} {href}"

        # 같은 도메인 내의 포켓몬 관련 하위 HTML 페이지 탐색
        if "morningkids.net" in href and href != BASE_URL and href.endswith(".html"):
            matched_gen = next((g for g in target_gens if g in combined), None)
            # ko-2, ko-3 등 페이지 번호로 나뉜 경우도 포함
            if matched_gen or re.search(r'pokemon-ko-[2-9]\.html', href):
                gen_label = matched_gen if matched_gen else "4~8세대_모음"
                if (gen_label, href) not in sub_pages:
                    sub_pages.append((gen_label, href))

    # 만약 메인 페이지 자체에 이미지가 바로 있는 경우 대비 (태그 제한 없이 전체 탐색)
    for img in soup.find_all("img"):
        src = img.get("data-src") or img.get("src")
        if src and not any(x in src.lower() for x in ["logo", "icon", "flag", "banner"]):
            full_url = urljoin(BASE_URL, src)
            # 썸네일 접미사 제거하여 원본 추정
            full_url = re.sub(r'(-thumb|_small|-s|-min)(\.[a-zA-Z]+)$', r'\2', full_url)
            alt = img.get("alt") or os.path.basename(full_url)
            direct_images.append(("4~8세대", alt, full_url))

    downloaded_files = []

    # 하위 페이지가 발견되면 각 페이지에 들어가서 이미지 추출
    if sub_pages:
        print(f"총 {len(sub_pages)}개의 하위 페이지를 발견했습니다. 이미지를 수집합니다...")
        for gen_label, page_url in sub_pages:
            try:
                p_res = session.get(page_url, timeout=10)
                p_res.encoding = p_res.apparent_encoding
                p_soup = BeautifulSoup(p_res.text, "html.parser")

                for img in p_soup.find_all("img"):
                    src = img.get("data-src") or img.get("src")
                    if not src or any(x in src.lower() for x in ["logo", "icon", "flag", "banner", "button"]):
                        continue

                    full_url = urljoin(page_url, src)
                    full_url = re.sub(r'(-thumb|_small|-s|-min)(\.[a-zA-Z]+)$', r'\2', full_url)
                    alt = img.get("alt") or os.path.basename(full_url)
                    direct_images.append((gen_label, alt, full_url))
                time.sleep(0.3)
            except Exception as e:
                print(f"페이지 접속 실패 ({page_url}): {e}")

    # 수집된 이미지 URL 중복 제거 후 다운로드
    seen_urls = set()
    for gen_label, alt_name, img_url in direct_images:
        if img_url in seen_urls:
            continue
        seen_urls.add(img_url)

        safe_name = re.sub(r'[\\/*?:"<>|]', "", alt_name).strip()
        if not safe_name:
            safe_name = os.path.basename(img_url)
        if not safe_name.lower().endswith((".jpg", ".jpeg", ".png", ".gif")):
            ext = os.path.splitext(img_url)[1].split("?")[0] or ".jpg"
            safe_name += ext

        gen_folder = os.path.join(TEMP_DIR, gen_label)
        os.makedirs(gen_folder, exist_ok=True)
        file_path = os.path.join(gen_folder, safe_name)

        # 파일명 중복 방지
        counter = 1
        base_path, ext = os.path.splitext(file_path)
        while os.path.exists(file_path):
            file_path = f"{base_path}_{counter}{ext}"
            counter += 1

        try:
            img_data = session.get(img_url, timeout=10).content
            # 너무 작은 파일(1KB 미만 깨진 이미지나 아이콘) 제외
            if len(img_data) < 1024:
                continue
            with open(file_path, "wb") as f:
                f.write(img_data)
            downloaded_files.append(file_path)
            print(f"다운로드 완료: [{gen_label}] {os.path.basename(file_path)}")
            time.sleep(0.15)
        except Exception as e:
            print(f"실패 ({img_url}): {e}")

    # ZIP 압축
    if downloaded_files:
        print(f"\n총 {len(downloaded_files)}장의 이미지를 '{OUTPUT_ZIP}' 파일로 압축 중...")
        with zipfile.ZipFile(OUTPUT_ZIP, "w", zipfile.ZIP_DEFLATED) as zipf:
            for file_path in downloaded_files:
                arcname = os.path.relpath(file_path, TEMP_DIR)
                zipf.write(file_path, arcname)
        print(f"성공! '{OUTPUT_ZIP}' 파일 생성이 완료되었습니다.")
    else:
        print("\n[진단용] 페이지에서 이미지를 찾지 못했습니다. 사이트가 JavaScript로 렌더링되거나 접근이 차단되었을 수 있습니다.")

if __name__ == "__main__":
    download_gen4_to_8()
