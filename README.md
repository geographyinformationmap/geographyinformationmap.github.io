# 전국 학생총회 지도

https://geographyinformationmap.github.io/

전국 대학 학생총회의 일정, 참석 인원, 정족수, 결과, 중계를 보여 주는 지도입니다.

- 자료: `events.json` (학교별 총회와 출처)
- 화면: `tools/template.html`
- 만들기: `python3 tools/build.py` (자료를 검사한 뒤 `index.html`, `sitemap.xml`, `robots.txt`를 다시 만듭니다)
- 검색엔진 소유 확인 값: `tools/verify.json`

행정경계는 통계청 2018년 경계를 단순화한 것입니다(southkorea-maps). 삽화는 Gemini로 만들었습니다. D3와 topojson-client는 ISC 라이선스입니다.
