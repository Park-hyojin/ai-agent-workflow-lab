# 재고 입출고 기능 명세

- 상태: 설계 승인 완료, 구현 전
- 작성일: 2026-12-29
- 단계: 04. Superpowers 기반 개발
- 구현 계획: [plan.md](plan.md)
- 업무 규칙: [docs/03_skill_discovery.md](../../docs/03_skill_discovery.md) 8장
- 용어: [GLOSSARY.md](../../GLOSSARY.md)

## 1. 목적과 범위

상품 관리 API에 입고와 출고를 추가해 상품별 현재 재고를 관리한다.
Superpowers 개발 절차를 실습하는 과제이며, 05단계 주문 차감의 기반이 된다.

- **포함:** 입고, 출고, 상품 응답의 재고 표시, 기존 `inventory.db` 반영
- **제외:** 주문, 재고 변동 이력, 재고 정정, 입출고 중복 방지
- **허용하지 않는 결과:** 음수 재고, 정수가 아닌 재고, 거부된 요청에 의한 재고 변경, 기존 상품 손실
- **제약:** Python 표준 `sqlite3`와 기존 FastAPI·Pydantic만 사용하고 의존성은 추가하지 않는다.

### 적용하는 업무 규칙

1. 상품은 재고 0으로 시작하며 기존 상품도 0으로 본다.
2. 입고와 출고 수량은 1 이상의 정수다.
3. 재고를 초과하는 출고는 전체 거부하고 재고를 유지한다.

## 2. API 계약

| 메서드 | 경로 | 성공 | 오류 |
|---|---|---:|---|
| POST | `/products` | 201 | 422 |
| GET | `/products/{product_id}` | 200 | 404, 422 |
| POST | `/products/{product_id}/stock/receive` | 200 | 404, 409, 422 |
| POST | `/products/{product_id}/stock/issue` | 200 | 404, 409, 422 |

- 입고와 출고 요청 본문: `{"quantity": 10}`
- 네 API의 성공 응답은 모두 `id`, `name`, `stock`을 반환하며 `stock`의 의미는 아래 표와 같다.
- 기존 `id`와 `name`은 유지하고, 테스트의 엄격한 응답 키 검증도 유지한다.
- 별도 기록을 생성하지 않으므로 입고와 출고의 성공 코드는 201이 아닌 200이다.

| 성공 응답 | `stock`의 의미 | 예시 |
|---|---|---|
| 상품 등록 | 초기 재고, 항상 0 | `{"id": 1, "name": "키보드", "stock": 0}` |
| 상품 조회 (재고 10일 때) | 현재 재고 | `{"id": 1, "name": "키보드", "stock": 10}` |
| 입고 (재고 0에서 10 입고) | 변경 후 재고 | `{"id": 1, "name": "키보드", "stock": 10}` |
| 출고 (재고 10에서 3 출고) | 변경 후 재고 | `{"id": 1, "name": "키보드", "stock": 7}` |

| 상황 | 상태 코드 | 본문 |
|---|---:|---|
| 없는 상품 | 404 | `{"detail": "Product not found"}` |
| 재고 초과 출고 | 409 | `{"detail": "Insufficient stock"}` |
| 입고 상한 초과 | 409 | `{"detail": "Stock limit exceeded"}` |
| 잘못된 수량 또는 상품 ID | 422 | FastAPI 기본 형식 |

모든 거부 요청에서 기존 재고를 유지한다.

## 3. 수량과 상품 ID 검증

- `quantity`는 1~1,000,000의 정수다. **100만은 실습용 정책이며 실제 업무 기준이 아니다.** 이름 있는 상수로 정의하고 이 점을 주석에 적는다.
- `quantity`에만 엄격한 정수 검증을 적용한다.
- 누락, `null`, `"10"`, `10.0`, `1.5`, `true`, 0, 음수, 1,000,001 이상은 모두 422로 거부한다.
- `product_id`는 기존 조회 API와 같은 1~`2^63-1` 범위로 검증한다.
- 누적 재고에는 업무상 상한을 두지 않는다. SQLite 정수 최댓값 `2^63-1`만 기술적 상한으로 둔다.

## 4. 저장 구조와 갱신

```sql
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    stock INTEGER NOT NULL DEFAULT 0
        CHECK (typeof(stock) = 'integer' AND stock >= 0)
)
```

```sql
-- 입고: limit = SQLITE_MAX_INTEGER - quantity
UPDATE products SET stock = stock + :quantity
WHERE id = :id AND stock <= :limit
RETURNING id, name, stock;

-- 출고
UPDATE products SET stock = stock - :quantity
WHERE id = :id AND stock >= :quantity
RETURNING id, name, stock;
```

1. 별도의 사전 조회 없이 `UPDATE`로 조건 검사와 갱신을 함께 수행한다.
2. 행이 반환되면 200으로 응답한다.
3. 행이 없으면 같은 트랜잭션에서 상품 존재 여부를 확인한다. 상품이 없으면 404, 있으면 409다.

정상 흐름에서는 조건부 `UPDATE`가 상한 초과와 재고 부족을 거른다.
`CHECK`는 코드 오류나 직접 쓰기에 대비한 최종 무결성 보호 수단이다.
SQLite는 정수 범위를 넘는 덧셈 결과를 실수로 바꾸므로 `typeof` 검사가 필요하다.

## 5. 기존 DB 반영

`init_db()`는 서버 시작 시 다음 순서로 동작한다.

1. `CREATE TABLE IF NOT EXISTS`를 실행한다.
2. `PRAGMA table_info(products)`로 `stock` 유무를 확인한다.
3. 없을 때만 `ALTER TABLE products ADD COLUMN`을 실행한다.

- 컬럼 정의는 상수 하나로 두고 `CREATE`와 `ALTER`에서 함께 사용해 신규 DB와 기존 DB의 제약을 같게 한다.
- 기존 상품의 `id`와 `name`을 보존하고 재고는 0으로 시작한다.
- 이미 `stock`이 있으면 변경하지 않고 기존 재고를 보존한다. 이 컬럼의 제약까지 검사하지는 않는다.

### 실습용 DB 백업과 최초 반영

별도 승인 후 진행한다. 세부 절차는 plan.md의 승인 단계 A를 따른다.

- 서버를 종료한 상태에서 Python 표준 라이브러리의 `sqlite3.Connection.backup()`을 사용한다.
- 백업 파일은 `inventory.backup.db`이며, 이미 있으면 덮어쓰지 않고 중단한다.
- 백업은 일회성 작업이므로 앱 코드에 포함하지 않는다.

## 6. 검토한 방안

| 결정 | 채택 | 제외한 방안과 이유 |
|---|---|---|
| 재고 조회 | 상품 응답에 `stock` 추가 | 별도 조회 API: 호출 증가<br>입출고 응답만: 변경 없이 조회 불가 |
| API 형태 | `receive`, `issue` 분리 | `stock-movements`: 이력이 있는 것처럼 보임<br>`PATCH`: 입고와 출고의 의미 상실 |
| 수량 상한 | 요청당 100만 | 누적 업무 상한: 재고 복원 규칙까지 복잡해짐<br>요청당 `2^63-1`: 업무상 제한이 사실상 없음 |
| 저장 구조 | `products.stock` | `stocks` 테이블 분리: JOIN과 재고 행 관리 필요 |
| 오버플로 방지 | 조건부 `UPDATE`와 `CHECK` | `CHECK`만 사용: 초과 시 500 응답 |
| 기존 DB 반영 | 시작 시 컬럼 확인 | `user_version`: 현재 규모에 과함<br>수동 스크립트: 실행 누락 위험 |

## 7. 검증 요구사항

구현 전에 테스트를 먼저 작성해 실패를 확인한다. 모든 테스트는 임시 DB를 사용한다.

- **상품:** 등록 시 재고 0, 조회 시 저장된 재고 반환, 엄격한 응답 키 검증 유지
- **입고:** 정상 증가, 누적, 1과 1,000,000 경계, 다른 상품의 재고 유지, 재시작 후 재고 유지
- **출고:** 일부 출고, 전량 출고, 1과 1,000,000 경계, 재고 초과와 재고 0에서 거부, 다른 상품의 재고 유지
- **입력 오류:** 3장의 잘못된 수량과 `10**30`, 잘못된 상품 ID를 두 API에서 422로 거부하고 기존 재고 유지
- **없는 상품:** 두 API에서 상태 코드 404와 오류 본문을 함께 확인하고 기존 상품의 재고 유지. 미구현 경로의 404와 구분하기 위함이다.
- **정수 상한:** 최댓값에 정확히 도달하는 입고는 성공, 1을 초과하면 409와 재고 유지
- **DB 제약:** 신규 DB와 기존 구조에서 마이그레이션한 DB 모두 `-1`과 `1.5`의 직접 쓰기 및 정수 범위 초과를 거부하고 기존 재고 유지. `10.0`은 SQLite가 정수로 변환할 수 있으므로 실수 저장 거부 테스트에 사용하지 않는다.
- **DB 반영:** 이전 구조의 임시 DB에서 데이터 보존, 멱등성, 앱 시작 후 입고 동작 확인

구현 전 실패는 의도한 기능의 미구현에 따른 실패여야 한다.
import 오류, 테스트 수집 오류, 환경 구성 오류는 인정하지 않는다.

## 8. 예상 변경 파일

| 파일 | 내용 |
|---|---|
| `app/database.py` | 컬럼 정의와 기존 DB 반영 |
| `app/main.py` | 요청·응답 모델과 입고·출고 API |
| `tests/conftest.py` | 이전 구조의 임시 DB fixture |
| `tests/test_database.py` (신규) | DB 제약과 반영 테스트 |
| `tests/test_products.py` | 상품 응답 기대값 |
| `tests/test_stock.py` (신규) | 입고와 출고 테스트 |
| `README.md` | API 문서, 구현 상태, 학습 문서 안내 |
| `PLAN.md`, `docs/04_superpowers.md` (신규) | 진행 상태와 학습 기록. 별도 승인 후 작성 |

`GLOSSARY.md`는 용어가 바뀌지 않아 수정하지 않는다.

## 9. 알려진 제한

- 입출고 요청을 재전송하면 중복 반영될 수 있다. 03단계에서 확정한 제한이다.
- 조건 검사와 갱신은 한 문장으로 처리하지만, 동시 요청 테스트는 이번 범위에 없다.
- 재고 변동의 원인을 추적하거나 실제 수량과의 차이를 정정할 수 없다.

## Comments
