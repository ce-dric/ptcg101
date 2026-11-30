# PTCG101 로드맵

최종 갱신: 2026-11-30. 기준 커밋은 main `690a484`.

원칙은 [docs/principles.md](principles.md)다. 화면에 나오는 카드명과 카드 이미지는 한국판만 쓴다. 일본 공식 사이트는 덱 번호, 구성, 장수, 컬렉션 번호의 출처다. `jp_source`는 출처 링크이고 카드 이미지가 아니다. 검증 전 값은 `pending`이다. 019 시안 덱 코드와 분류 장수 22/19/19는 확정값이 아니다. 이미지 이용을 확인하기 전에는 `image_url`을 저장하지 않는다.

## MVP 체크리스트

| # | 항목 | 상태 | 이슈·PR |
| --- | --- | --- | --- |
| 1 | No.001~100 일본 데이터 수집 | 완료 | [#2](https://github.com/ce-dric/ptcg101/issues/2), [PR #16](https://github.com/ce-dric/ptcg101/pull/16). 100개 덱 모두 60장. 번호 근거는 [#37](https://github.com/ce-dric/ptcg101/issues/37), [PR #41](https://github.com/ce-dric/ptcg101/pull/41). face 11, id-rule 865, none 16. id-rule은 검증 완료로 올리지 않음 |
| 2 | No.101 별도 자료 확보·검증 | 완료(미확인) | [#7](https://github.com/ce-dric/ptcg101/issues/7), [PR #19](https://github.com/ce-dric/ptcg101/pull/19). 공개 자료의 번호가 서로 달라 `source_missing`. 구성을 확정값으로 넣지 않음 |
| 3 | 전체 60장 검증 | 완료 | [#6](https://github.com/ce-dric/ptcg101/issues/6), [PR #22](https://github.com/ce-dric/ptcg101/pull/22). 100개 덱 모두 60장. 한일 구성 차이는 확인 전. 화면용 파일은 [PR #41](https://github.com/ce-dric/ptcg101/pull/41)에서 한국판 카드명 16장으로 다시 맞췄다 |
| 4 | 한국판 카드명·번호 매핑 | 진행 중 | No.019는 [#3](https://github.com/ce-dric/ptcg101/issues/3), [PR #23](https://github.com/ce-dric/ptcg101/pull/23). 이름 16장, 이미지 URL 없음. 전체 덱은 [#5](https://github.com/ce-dric/ptcg101/issues/5). 남은 분류는 [#38](https://github.com/ce-dric/ptcg101/issues/38) |
| 5 | 한국판 이미지 확보·이용 조건 확인 | 막힘 | 미확보 목록은 [#15](https://github.com/ce-dric/ptcg101/issues/15), [PR #18](https://github.com/ce-dric/ptcg101/pull/18). 892장 모두 URL 없음. 준비 중 표시는 [PR #39](https://github.com/ce-dric/ptcg101/pull/39), [PR #45](https://github.com/ce-dric/ptcg101/pull/45). 이용 허락 문의와 이미지 확보는 사용자 결정 |
| 6 | 한국 덱 코드 생성·조회 검증 | 막힘 | [#4](https://github.com/ce-dric/ptcg101/issues/4), [PR #21](https://github.com/ce-dric/ptcg101/pull/21). 발급은 공식 서버 수동. 시안 코드는 구성 미확인이라 데이터에 없음. 남은 수동 발급은 사용자 작업 |
| 7 | 덱 번호·포켓몬 이름 검색 | 진행 중 | [#8](https://github.com/ce-dric/ptcg101/issues/8), [PR #39](https://github.com/ce-dric/ptcg101/pull/39). 이름 검색과 019·19는 된다. `1`·`01`이 다른 덱까지 집는 보정은 [#43](https://github.com/ce-dric/ptcg101/issues/43). 타입·주요 카드 필터는 [#33](https://github.com/ce-dric/ptcg101/issues/33) |
| 8 | 모바일 상세 페이지 | 완료 | [#9](https://github.com/ce-dric/ptcg101/issues/9), [PR #45](https://github.com/ce-dric/ptcg101/pull/45). 60장 목록, 합산 장수, verified일 때만 코드 복사. 320px에서 가로 스크롤 없음. 자동 검증은 [#36](https://github.com/ce-dric/ptcg101/issues/36). 접근성은 [#34](https://github.com/ce-dric/ptcg101/issues/34) |
| 9 | GitHub 데이터셋 공개 | 진행 중 | JSON은 main에 있음. 체크리스트는 [#35](https://github.com/ce-dric/ptcg101/issues/35). 저장소 public 전환은 사용자 결정 |
| 10 | 웹사이트 배포 | 막힘 | CI는 [#11](https://github.com/ce-dric/ptcg101/issues/11), [PR #42](https://github.com/ce-dric/ptcg101/pull/42)로 완료. 배포 도메인은 사용자 결정이라 실제 배포는 막혀 있다 |

스키마와 원칙은 [#1](https://github.com/ce-dric/ptcg101/issues/1), [PR #17](https://github.com/ce-dric/ptcg101/pull/17). 운영 초안 10개 중 No.019는 확인된 한국어 이름이고, 나머지는 미매핑이다. 비공식 안내와 제보 링크는 [#10](https://github.com/ce-dric/ptcg101/issues/10), [PR #46](https://github.com/ce-dric/ptcg101/pull/46). 공유 문구는 [#13](https://github.com/ce-dric/ptcg101/issues/13), [PR #47](https://github.com/ce-dric/ptcg101/pull/47). 공유 이미지는 글자 이미지이고 카드 사진이 아니다.

## 열린 충돌

열린 기능 PR은 없다. [#43](https://github.com/ce-dric/ptcg101/issues/43)이 `web/src/search.ts`를 맡고, [#33](https://github.com/ce-dric/ptcg101/issues/33)이 목록 필터를 맡는다. 같은 파일을 건드리면 먼저 열린 PR이 머지된 뒤 나머지가 rebase한다. [PR #44](https://github.com/ce-dric/ptcg101/pull/44)는 닫혔다. 그 브랜치의 `data/cards.json`으로 충돌을 풀지 않는다.

## 우선순위

- `priority:high`: #5, #35, #36, #38, #43. #9, #10은 머지됨.
- `priority:normal`: #12, #33, #34. #13, #14는 머지됨.
- `priority:low`: #25 덱 비교, #26 덱 개조, #27 카드 역검색, #28 보유 체크, #29 제보 화면, #30 입문 가이드, #31 다른 시리즈, #32 다국어 UI.

제목에 `대기:`가 있으면 의존 이슈가 머지되기 전에 집지 않는다. #33, #34, #35, #36, #43은 의존이 풀려 제목에서 `대기`를 뺀다. #38은 #5 머지 전까지 대기한다. high 또는 normal이 열려 있으면 low는 집지 않는다.

## 사용자 결정 필요

이 항목은 이슈로 만들지 않는다.

- 배포 도메인
- 공식 이미지와 SNS 사진의 이용 허락 문의
- 저장소를 public으로 전환할지
- PTCG101 상표·도메인 중복 확인
- No.101 실물. 공개 자료만으로는 구성이 갈린다
- No.019 한국 덱 코드 수동 발급과 인쇄 화면 대조. 매핑된 한국 카드 번호가 생긴 뒤에 사람이 한다. 에이전트는 공식 서버에 발급 요청을 보내지 않는다
