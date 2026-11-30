# PTCG101 로드맵

최종 갱신: 2026-11-30. 기준 커밋은 main `3b3dd1e`. 10개 항목의 점검 결과는 [qa.md](qa.md)다.

원칙은 [docs/principles.md](principles.md)다. 화면에 나오는 카드명과 카드 이미지는 한국판만 쓴다. 일본 공식 사이트는 덱 번호, 구성, 장수, 컬렉션 번호의 출처다. `jp_source`는 출처 링크이고 카드 이미지가 아니다. 검증 전 값은 `pending`이다. 019 시안 덱 코드와 분류 장수 22/19/19는 확정값이 아니다. 이미지 이용을 확인하기 전에는 `image_url`을 저장하지 않는다.

## MVP 체크리스트

| # | 항목 | 상태 | 이슈·PR |
| --- | --- | --- | --- |
| 1 | No.001~100 일본 데이터 수집 | 완료 | [#2](https://github.com/ce-dric/ptcg101/issues/2), [PR #16](https://github.com/ce-dric/ptcg101/pull/16). 100개 덱 모두 60장. 번호 근거는 [#37](https://github.com/ce-dric/ptcg101/issues/37), [PR #41](https://github.com/ce-dric/ptcg101/pull/41). face 11, id-rule 865, none 16. id-rule은 검증 완료로 올리지 않음 |
| 2 | No.101 별도 자료 확보·검증 | 완료(미확인) | [#7](https://github.com/ce-dric/ptcg101/issues/7), [PR #19](https://github.com/ce-dric/ptcg101/pull/19). 공개 자료의 번호가 서로 달라 `source_missing`. 구성을 확정값으로 넣지 않음 |
| 3 | 전체 60장 검증 | 완료 | [#6](https://github.com/ce-dric/ptcg101/issues/6), [PR #22](https://github.com/ce-dric/ptcg101/pull/22). 100개 덱 모두 60장. 한일 구성 차이는 확인 전. 상태는 `pending` |
| 4 | 한국판 카드명·번호 매핑 | 완료 | [#5](https://github.com/ce-dric/ptcg101/issues/5), [PR #51](https://github.com/ce-dric/ptcg101/pull/51), 그림 거리 재확인 [PR #76](https://github.com/ce-dric/ptcg101/pull/76). 거리가 60을 넘는 24장은 이름을 비웠고, 근거 있는 기본 에너지 Alumi 5장은 넣었다. 한국어 이름 761장. 이미지 URL 없음. 분류는 포켓몬 743, 트레이너스 5, 에너지 16, 미분류 128 |
| 5 | 한국판 이미지 확보·이용 조건 확인 | 막힘 | 미확보 목록은 [#15](https://github.com/ce-dric/ptcg101/issues/15), [PR #18](https://github.com/ce-dric/ptcg101/pull/18). 892장 모두 URL 없음. 준비 중 표시는 [PR #39](https://github.com/ce-dric/ptcg101/pull/39), [PR #45](https://github.com/ce-dric/ptcg101/pull/45). 이용 허락 문의와 이미지 확보는 사용자 결정 |
| 6 | 한국 덱 코드 생성·조회 검증 | 막힘 | [#4](https://github.com/ce-dric/ptcg101/issues/4), [PR #21](https://github.com/ce-dric/ptcg101/pull/21). 발급은 공식 서버 수동. 시안 코드는 구성 미확인이라 데이터에 없음. 남은 수동 발급은 사용자 작업 |
| 7 | 덱 번호·포켓몬 이름 검색 | 완료 | [#43](https://github.com/ce-dric/ptcg101/issues/43), [PR #49](https://github.com/ce-dric/ptcg101/pull/49). 타입·주요 카드는 [#33](https://github.com/ce-dric/ptcg101/issues/33), [PR #50](https://github.com/ce-dric/ptcg101/pull/50) |
| 8 | 모바일 상세 페이지 | 완료 | [#9](https://github.com/ce-dric/ptcg101/issues/9), [PR #45](https://github.com/ce-dric/ptcg101/pull/45), 자동 검증 [PR #55](https://github.com/ce-dric/ptcg101/pull/55). 320px 상세는 넘치지 않음. 목록 320px는 [#59](https://github.com/ce-dric/ptcg101/issues/59), [PR #60](https://github.com/ce-dric/ptcg101/pull/60). 접근성은 [#34](https://github.com/ce-dric/ptcg101/issues/34), [PR #53](https://github.com/ce-dric/ptcg101/pull/53) |
| 9 | GitHub 데이터셋 공개 | 막힘 | 체크리스트는 [#35](https://github.com/ce-dric/ptcg101/issues/35), [PR #57](https://github.com/ce-dric/ptcg101/pull/57). JSON은 main에 있음. 저장소 public 전환은 사용자 결정 |
| 10 | 웹사이트 배포 | 막힘 | CI는 [#11](https://github.com/ce-dric/ptcg101/issues/11), [PR #42](https://github.com/ce-dric/ptcg101/pull/42)로 완료. 배포 도메인은 사용자 결정이라 실제 배포는 막혀 있다 |

스키마와 원칙은 [#1](https://github.com/ce-dric/ptcg101/issues/1), [PR #17](https://github.com/ce-dric/ptcg101/pull/17). 운영 초안 10개는 매핑된 한국어 이름을 쓴다. 비어 있는 카드는 준비 중이다. 비공식 안내와 제보 링크는 [#10](https://github.com/ce-dric/ptcg101/issues/10), [PR #46](https://github.com/ce-dric/ptcg101/pull/46). 공유 문구는 [#13](https://github.com/ce-dric/ptcg101/issues/13), [PR #47](https://github.com/ce-dric/ptcg101/pull/47). 공유 이미지는 글자 이미지이고 카드 사진이 아니다.

## 열린 일

열린 이슈와 열린 PR은 없다. 다른 시리즈 문서는 [PR #70](https://github.com/ce-dric/ptcg101/pull/70), 다국어 UI는 [PR #72](https://github.com/ce-dric/ptcg101/pull/72)로 머지되었다. 카드명과 이미지는 언어를 바꿔도 한국판이다. [PR #64](https://github.com/ce-dric/ptcg101/pull/64)와 [PR #44](https://github.com/ce-dric/ptcg101/pull/44)는 닫혔다.

## 우선순위

- `priority:high`: #5, #9, #10, #35, #36, #38, #43, #59는 머지됨.
- `priority:normal`: #12, #13, #14, #33, #34는 머지됨.
- `priority:low`: #25 [PR #61](https://github.com/ce-dric/ptcg101/pull/61), #26 [PR #62](https://github.com/ce-dric/ptcg101/pull/62), #27 [PR #63](https://github.com/ce-dric/ptcg101/pull/63), #28 [PR #65](https://github.com/ce-dric/ptcg101/pull/65), #29 [PR #66](https://github.com/ce-dric/ptcg101/pull/66), #30 [PR #68](https://github.com/ce-dric/ptcg101/pull/68), #31 [PR #70](https://github.com/ce-dric/ptcg101/pull/70), #32 [PR #72](https://github.com/ce-dric/ptcg101/pull/72)는 머지됨.

제목에 `대기:`가 있으면 의존 이슈가 머지되기 전에 집지 않는다. 지금 열린 이슈에는 그 접두가 없다. high와 normal은 남아 있지 않다.

## 사용자 결정 필요

이 항목은 이슈로 만들지 않는다.

- 배포 도메인
- 공식 이미지와 SNS 사진의 이용 허락 문의
- 저장소를 public으로 전환할지
- PTCG101 상표·도메인 중복 확인
- No.101 실물. 공개 자료만으로는 구성이 갈린다
- No.019 한국 덱 코드 수동 발급과 인쇄 화면 대조. 매핑된 한국 카드 번호가 생긴 뒤에 사람이 한다. 에이전트는 공식 서버에 발급 요청을 보내지 않는다
