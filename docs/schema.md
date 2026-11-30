# 데이터 스키마

[기본 원칙](principles.md)의 v1 필드를 따른다. 확인하지 않은 데이터의 상태 값은 `pending`이다. `unverified`는 쓰지 않는다.

019 시안에 적힌 덱 코드와 카테고리 장수(포켓몬, 트레이너스, 에너지)는 화면 시안 예시일 뿐 검증된 값이 아니다. 재조회와 수집으로 확인하기 전에는 `data/`에 넣지 않는다.

## 저장 파일

모두 JSON 배열이다. 알 수 없는 필드는 거부한다.

### decks.json

| 필드 | 형식 | 설명 |
| --- | --- | --- |
| `deck_no` | `"019"` 같은 3자리 문자열 | 001~101. 숫자의 `19`는 허용하지 않는다 |
| `series` | `"MC"` | 시리즈 코드 |
| `featured_pokemon` | 한국어 이름 배열 | 예: 검증 후에만 채운다. 일본어 이름 금지 |
| `total_cards` | `60` | 이 제품의 덱 장수. 카테고리별 장수를 따로 저장하지 않는다 |
| `kr_deck_code` | 문자열 또는 `null` | 재조회 검증 전에는 `null` |
| `jp_source` | URL 또는 `null` | 일본 공식 덱 페이지 링크. 이미지로 표시하지 않는다 |
| `verification_status` | `pending`, `verified`, `mismatch`, `source_missing` | 기본값은 `pending` |

`verified`인 덱은 한국어 대표 포켓몬이 있고, No.001~100은 `jp_source`가 있으며, `deck_cards`의 장수 합이 60이다. `source_missing`은 공식 페이지를 찾지 못한 경우(No.101 후보)이며 `jp_source`를 두지 않는다. 이 상태의 60은 제품 규격을 가리킬 뿐 구성이 확인됐다는 뜻이 아니다.

### cards.json

| 필드 | 형식 | 설명 |
| --- | --- | --- |
| `card_id` | `"MC-562"`, `"MC-085-Alumi"`, `"MC-PSY"` | 공식 ID를 이 형식으로 바꾼 식별자. 가공이 다르면 접미사를 붙인다 |
| `collection_no` | `"562/742"` 또는 `null` | 컬렉션 번호. 기본 에너지는 `null` |
| `collection_no_basis` | `face`, `id-rule`, `none` | `face`는 카드면에서 읽은 번호. `id-rule`은 카드 ID 숫자와 분모 742 규칙이라 카드면 확인이 아니다. `none`은 기본 에너지처럼 번호가 없는 카드 |
| `name_ko` | 문자열 또는 `null` | 화면에 쓰는 한국어 카드명 |
| `name_ja` | 문자열 또는 `null` | 내부 매핑 키. 화면에 표시하지 않는다 |
| `category` | `포켓몬`, `트레이너스`, `에너지`, `energy`, `null` | 한국 카드 DB에서 같은 카드로 확인한 분류. 기본 에너지는 `energy`. 확인 전은 `null`이며 실패가 아니다 |
| `image_url` | URL 또는 `null` | 한국판 이미지. 일본판 호스트는 거부 |
| `image_source` | 문자열 또는 `null` | 출처 설명 또는 출처 URL |
| `image_permission` | `pending`, `official`, `granted`, `denied` | 기본값은 `pending` |

`image_permission`이 `pending`이거나 `denied`이면 `image_url`은 `null`이다. `official`(한국 공식 DB, 이용 조건을 확인한 참조)과 `granted`(제공자 허락)만 URL을 가질 수 있고, 그때는 `image_source`가 필요하다. 이미지 파일 자체는 저장소에 넣지 않는다.

### deck_cards.json

```json
{"deck_no": "019", "cards": [{"card_id": "MC-562", "quantity": 1}]}
```

한 덱이 한 객체다. 카드 행을 파일 루트에 평탄하게 두지 않는다. `card_id`는 `cards.json`에 있어야 하고, 한 덱 안에서는 한 번만 나온다. 장수 합은 60을 넘지 않는다.

### deck_codes.json

| 필드 | 형식 | 설명 |
| --- | --- | --- |
| `deck_no` | `"019"` | |
| `kr_deck_code` | 문자열 또는 `null` | 검증 전에는 `null` |
| `verification_status` | decks와 같은 값 | 코드 자체의 검증 상태 |
| `verified_at` | ISO 8601 시각 또는 `null` | `verified`일 때만 채운다 |

코드를 넣을 때는 `decks.kr_deck_code`와 `deck_codes.kr_deck_code`가 대소문자까지 같아야 하고, 양쪽 모두 `verified`여야 한다.

## 화면용 변환

사이트는 `cards.json`을 그대로 그리지 않는다. `ptcg101.public.to_public_dataset` 결과만 쓴다.

- `name_ja`와 `collection_no_basis` 키는 없다. 한국어 이름이 없으면 `name_status`가 `준비 중`이다. `id-rule` 번호는 화면에서 확정된 카드면 번호로 쓰지 않는다.
- 보여 줄 한국판 이미지가 없으면 `image_url`은 `null`이고 `image_status`는 `준비 중`이다.
- `category_counts`는 카드 장수를 합산한다. `energy`는 화면에서 `에너지`로 바꾼다. 분류가 `null`이면 `미분류`이며, 시안 숫자로 채우지 않는다.
- `jp_source`는 '일본 공식 덱 정보' 링크일 뿐, 이미지 주소가 아니다.
- `verification_label`은 `검증 전`, `검증됨`, `불일치`, `미확인` 중 하나다.

목록 필터(전체 덱, 포켓몬 ex, 메가진화 ex, 포켓몬 타입, 주요 카드)는 저장된 컬럼이 아니라 화면에서 한국어 카드명으로 나눈다.

## 스키마 파일

`data/schema/*.schema.json`은 모델에서 뽑은 JSON Schema다. 모델을 바꾸면 아래를 다시 실행하고 함께 커밋한다.

```bash
python -c "from pathlib import Path; from ptcg101.schema_export import write_schemas; write_schemas(Path('data/schema'))"
```
