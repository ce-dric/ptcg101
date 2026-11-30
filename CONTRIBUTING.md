# 기여 가이드

작업 전에 [기본 원칙](docs/principles.md)을 읽는다. 사이트와 문서의 문장은 한국어로 쓴다.

## 데이터

- 일본 공식 사이트에서 가져오는 값은 덱 번호, 덱 구성, 장수, 컬렉션 번호뿐이다.
- 화면에 나오는 카드명과 카드 이미지는 한국판만 쓴다. `name_ja`는 내부 매핑 키로만 두고 화면에 그리지 않는다.
- 한국판 이미지가 없으면 `image_url`을 비우고 '준비 중'으로 표시한다. 일본판 이미지로 바꾸지 않는다. 샘플, 목업, 테스트 픽스처도 같다.
- 카드 이미지 파일과 원본 HTML 캐시는 커밋하지 않는다. 이미지의 URL, 출처, 이용 상태만 기록한다.
- 확인하지 않은 값은 `verification_status=pending`, `image_permission=pending`으로 둔다. `unverified`라는 값은 쓰지 않는다.
- 덱 코드는 한국 공식 덱메이커에서 만들어 재조회한 뒤에만 넣는다. 시안 예시 코드와 카테고리 장수는 확정 데이터가 아니다.
- 수집 요청 사이에는 1초 이상 쉬고, robots.txt와 사이트 이용 조건을 따른다. 접근 제한을 우회하지 않는다.
- 카드 정보를 지어내지 않는다.

## 에이전트 작업 절차

1. `main`을 받은 뒤 `issue-<번호>-<slug>` 브랜치를 만든다.
2. 시작 전에 이슈에서 `status:todo`를 빼고 `status:in-progress`를 붙인다. 이미 진행 중이면 다른 이슈를 고른다.
3. PR 본문에 `Closes #<번호>`를 넣어 이슈와 연결한다.
4. 검사(`pytest`, `ruff check`, `python scripts/validate_dataset.py`)가 통과하면 스쿼시 머지하고 브랜치를 지운다.
5. 새로 필요한 일은 `status:todo`와 area 라벨이 있는 이슈로 남긴다.

스키마 필드를 바꿀 때는 `src/ptcg101/models.py`, `data/schema/`, `docs/schema.md`를 함께 고친다.
