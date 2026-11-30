# PTCG101 로드맵

최종 갱신: 2026-11-30. 기준 커밋은 main `075c0a7`. 이 문서 이후 추가한 이슈 번호는 Actions 적용 뒤 다시 적는다.

원칙은 [docs/principles.md](principles.md)다. 화면에 나오는 카드명과 카드 이미지는 한국판만 쓴다. 일본 공식 사이트는 덱 번호, 구성, 장수, 컬렉션 번호의 출처다. `jp_source`는 출처 링크이고 카드 이미지가 아니다. 검증 전 값은 `pending`이다. 019 시안 덱 코드와 분류 장수 22/19/19는 확정값이 아니다. 이미지 이용을 확인하기 전에는 `image_url`을 저장하지 않는다.

## MVP 체크리스트

| # | 항목 | 상태 | 이슈·PR |
| --- | --- | --- | --- |
| 1 | No.001~100 일본 데이터 수집 | 완료 | [#2](https://github.com/ce-dric/ptcg101/issues/2), [PR #16](https://github.com/ce-dric/ptcg101/pull/16). 100개 덱 모두 60장. 컬렉션 번호 분모 742는 표본 규칙이라 전수 확인은 후속 |
| 2 | No.101 별도 자료 확보·검증 | 완료(미확인) | [#7](https://github.com/ce-dric/ptcg101/issues/7), [PR #19](https://github.com/ce-dric/ptcg101/pull/19). 공개 자료의 번호가 서로 달라 `source_missing`. 구성을 확정값으로 넣지 않음 |
| 3 | 전체 60장 검증 | 진행 중 | 수집 단계는 60장 확인. 리포트 PR [#22](https://github.com/ce-dric/ptcg101/pull/22)가 [#6](https://github.com/ce-dric/ptcg101/issues/6)으로 열려 있고 main과 충돌 중 |
| 4 | 한국판 카드명·번호 매핑 | 진행 중 | [#3](https://github.com/ce-dric/ptcg101/issues/3) 브랜치 `issue-3-kr-mapping`, PR 없음. 전체 덱은 [#5](https://github.com/ce-dric/ptcg101/issues/5)가 #3 머지 후 |
| 5 | 한국판 이미지 확보·이용 조건 확인 | 진행 중 | 미확보 목록은 [#15](https://github.com/ce-dric/ptcg101/issues/15), [PR #18](https://github.com/ce-dric/ptcg101/pull/18). 892장 모두 이미지 없음. 이용 허락 확정은 사용자 결정. 허락 전 URL은 저장하지 않음 |
| 6 | 한국 덱 코드 생성·조회 검증 | 막힘 | [#4](https://github.com/ce-dric/ptcg101/issues/4), [PR #21](https://github.com/ce-dric/ptcg101/pull/21). 발급은 공식 서버 수동. 시안 코드는 구성 미확인이라 데이터에 없음. 남은 수동 발급은 사용자 작업 |
| 7 | 덱 번호·포켓몬 이름 검색 | 할 일 | [#8](https://github.com/ce-dric/ptcg101/issues/8) |
| 8 | 모바일 상세 페이지 | 할 일 | [#9](https://github.com/ce-dric/ptcg101/issues/9). 머지 후 화면 검증 이슈 |
| 9 | GitHub 데이터셋 공개 | 진행 중 | JSON은 main에 있음. 공개 체크리스트는 #6 다음. 저장소 public 전환은 사용자 결정 |
| 10 | 웹사이트 배포 | 할 일 | [#11](https://github.com/ce-dric/ptcg101/issues/11). 도메인은 사용자 결정. CI는 아직 없음 |

스키마와 원칙은 [#1](https://github.com/ce-dric/ptcg101/issues/1), [PR #17](https://github.com/ce-dric/ptcg101/pull/17). 운영 초안 10개는 [#14](https://github.com/ce-dric/ptcg101/issues/14), [PR #20](https://github.com/ce-dric/ptcg101/pull/20). 카드명은 미매핑이고 일본어 카드명을 본문에 넣지 않았다.

## 충돌 순서

1. [PR #22](https://github.com/ce-dric/ptcg101/pull/22)를 현재 main 위로 rebase한다. 겹치는 파일은 `README.md`, `scripts/README.md`다. No.101, 가이드, 수동 덱 코드 문단을 지우지 않는다.
2. `issue-3-kr-mapping`은 그 다음 README를 rebase한다. `data/cards.json`은 #3만 수정한다. 머지 전에 pending 이미지 URL 16장을 비운다.

## 우선순위

- `priority:high`: #3, #5, #6, #8, #9, #10, #11과 컬렉션 번호 근거, 남은 카드 분류, 데이터셋 공개 체크리스트, 모바일 상세 검증.
- `priority:normal`: #12, #13, 목록 필터, 접근성. #14는 머지됨.
- `priority:low`: 덱 비교, 덱 개조, 카드 역검색, 보유 체크, 제보 화면, 입문 가이드, 다른 시리즈, 다국어 UI.

제목에 `대기:`가 있으면 의존 이슈가 머지되기 전에 집지 않는다. high 또는 normal이 열려 있으면 low는 집지 않는다.

## 사용자 결정 필요

이 항목은 이슈로 만들지 않는다.

- 배포 도메인
- 공식 이미지와 SNS 사진의 이용 허락 문의
- 저장소를 public으로 전환할지
- PTCG101 상표·도메인 중복 확인
- No.101 실물. 공개 자료만으로는 구성이 갈린다
- No.019 한국 덱 코드 수동 발급과 인쇄 화면 대조. 매핑된 한국 카드 번호가 생긴 뒤에 사람이 한다. 에이전트는 공식 서버에 발급 요청을 보내지 않는다
