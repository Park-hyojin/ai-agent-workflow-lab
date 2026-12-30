# 주문 생성 API 구현 계획

> **실행 방법:** `superpowers:executing-plans`의 Native 방식으로 Task를 하나씩 실행한다. Task마다 결과를 보고하고 중단한다.

- **상태:** 구현 작업 완료
- **작성일:** 2026-12-30
- **설계 명세:** [spec.md](spec.md). 계획과 명세가 다르면 명세를 따르고 차이를 보고한다.
- **목표:** 주문 기록과 재고 차감을 한 트랜잭션으로 처리하는 `POST /orders`를 제공한다.
- **구조:** `init_db()`가 `orders`를 만들고 `connect()`가 외래 키 검사를 켠다. API는 조건부 `UPDATE` 후 `INSERT`하며 예외가 발생하면 함께 롤백한다.
- **기술:** Python 3.13, FastAPI, Pydantic, 표준 `sqlite3`, pytest, Ruff

**이 문서의 "예상"은 실행 전 예측이다. 실제 결과는 진행 기록에만 적는다.**

## 공통 제약

- 구현하는 동안 개발 서버를 꺼 둔다. `--reload` 서버가 켜져 있으면 코드 저장 즉시 실습용 DB가 변경될 수 있다.
- Task 1~3과 교차 검토에서는 `inventory.db`에 접근하지 않는다.
- 각 Task에 명시된 파일만 변경한다. 진행 기록을 위한 이 문서의 갱신은 예외다.
- 의존성을 추가하지 않고 불필요한 추상화를 만들지 않는다.
- 오류 문구 `Product not found`, `Insufficient stock`을 그대로 사용한다.
- 재고 `UPDATE`는 최초 구현부터 `WHERE id = :product_id`를 포함한다.
- 트랜잭션 안에서 예외를 삼키거나 중간에 커밋하지 않는다.
- 기존 테스트의 기대값과 검증 조건을 바꾸지 않는다.
- 검증 중 자동 수정 옵션을 사용하지 않는다.
- 의도적인 오류는 이 계획에서 다루지 않는다.

### 전체 검증

이 문서에서 "전체 검증"은 프로젝트 루트에서 실행하는 다음 세 명령을 뜻한다.

```powershell
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked python -m pytest -q
```

### TDD 규칙

[재고 입출고 계획의 TDD 규칙](../inventory-stock/plan.md#tdd-규칙)을 그대로 적용한다.

- **RED:** 예상한 원인으로 실패해야 구현을 시작한다. import, 수집, 환경 구성 오류는 인정하지 않는다.
- **GREEN:** 실패한 테스트를 통과시키는 최소 구현만 작성한다.
- **확인 테스트:** 처음부터 통과할 것으로 예상한다. 통과를 그대로 기록하고 억지로 실패시키지 않는다. 실패하면 원인을 조사한다.
- **REFACTOR:** 동작을 유지하며 정리하고 다시 검증한다.

## 실행 및 승인 정책

| 작업 | 정책 |
|---|---|
| Task 구현 | 사용자가 시작을 지시한 Task만 수행. 현재 세션에서 직접 구현하는 Native 방식 사용 |
| Task 완료 | 검증 결과를 보고하고 중단. 사용자가 검토하고 커밋한 뒤 지시하면 다음 Task로 진행 |
| 명령 실행 | 이 문서에 적힌 테스트와 전체 검증 명령만 허용 |
| Git 명령 | 조회를 포함해 사용자가 실행. Agent는 목적, 명령어, 예상 결과와 커밋 메시지를 제안 |
| 범위, API 계약, DB 구조 변경 | 중단하고 재승인 요청 |
| 계획 내 사소한 판단 | 진행 기록에 판단과 이유를 남기고 계속 |
| 설치, 설정 변경, 외부 통신, Subagent, Worktree | 금지 |
| Superpowers 보조 스크립트, `.superpowers/sdd/` | 실행 및 생성 금지. 진행 기록은 이 문서에 작성 |
| 실습용 DB 백업과 최초 반영 | 승인 단계 A에서 별도 승인 |

### 적용할 Skill

- **`test-driven-development`:** 각 Task의 첫 테스트를 작성하기 전에 적용한다.
- **`verification-before-completion`:** Task 완료, 정상 구현 검증, DB 반영 결과를 보고하기 전에 적용한다. 새로 실행한 결과만 근거로 사용한다.
- 같은 세션에 지침이 남아 있으면 이어서 적용한다. 새 세션이거나 불확실하면 다시 호출한다.

### 문서 상태 갱신

각 문서 상단의 상태를 다음 시점에 갱신한다.

| 시점 | `spec.md` | `plan.md` |
|---|---|---|
| Task 1 시작 | 변경 없음 | 구현 진행 중 |
| 정상 구현 검증 완료 | 구현 및 독립 교차 검토 완료 | 실습용 DB 반영 대기 |
| 승인 단계 A 완료 | 변경 없음 | 구현 작업 완료 |

정상 구현 검증 커밋과 디버깅 실습 기준 커밋 사이에는 `plan.md`만 변경한다.

### 임시 파일

승인된 검증 명령을 실행할 때 자동으로 생기는 다음 항목만 허용한다.

- pytest가 관리하는 `tmp_path` 디렉터리
- 테스트용 임시 DB와 SQLite가 관리하는 부속 파일
- 검증 명령에 수반되는 일반적인 캐시

Agent가 임의로 만드는 작업용 스크립트와 임시 자료, 별도 명령 실행은 프로젝트 안팎 모두 허용하지 않는다.

## 추가 점검 대상

놓치기 쉬운 경우이며 각 Task의 테스트에 포함했다.

1. 04단계 구조의 DB에서 `orders`가 생성되지 않음 (Task 1, 2)
2. 주문 거부가 기존 주문을 손상함 (Task 2)
3. 주문 ID와 상품 ID를 혼동함 (Task 2)
4. 요청의 `status`가 그대로 저장됨 (Task 2)
5. 재고 차감 후 주문 저장에 실패하면 재고만 줄어듦 (Task 2)

## 파일과 의존 관계

| 단계 | 파일 | 책임 | 선행 | 예상 전체 테스트 |
|---|---|---|---|---:|
| Task 1 | `app/database.py`, `tests/conftest.py`, `tests/test_database.py` | 주문 테이블, 외래 키, 기존 DB 반영 | 명세와 계획 커밋 | 130 |
| Task 2 | `app/main.py`, `tests/test_orders.py`(신규) | 주문 생성, 입력 검증, 원자성 | Task 1 | 170 |
| Task 3 | `app/main.py`, `tests/test_openapi.py`, `README.md` | OpenAPI 명세와 문서 | Task 2 | 176 |
| 교차 검토 | 승인된 수정이 있을 때만 해당 파일 | 독립 검토, 정상 구현 검증 커밋 | Task 3 | 176 이상 |
| 승인 단계 A | `inventory.backup-05.db`(신규), `inventory.db` | 백업과 최초 반영 | 교차 검토 | 해당 없음 |
| 실습 기준 확정 | 없음 | 디버깅 실습 기준 커밋 | 승인 단계 A | 해당 없음 |

명세와 계획의 커밋 제안: `docs: 주문 생성 API 명세 및 구현 계획 추가`

---

## Task 1: 주문 테이블과 외래 키

**파일**
- 수정: `app/database.py`, `tests/conftest.py`, `tests/test_database.py`

**인터페이스**
- 유지: `connect() -> Iterator[sqlite3.Connection]`, `init_db() -> None`
- 제공: `orders(id, product_id, quantity, status)`, fixture `stock_database`

**테스트 준비 코드**
- fixture `stock_database` (`tests/conftest.py`): `isolated_database`에 의존한다. `stock`이 있고 `orders`가 없는 04단계 구조의 DB에 `(1, "키보드", 7)`, `(2, "마우스", 0)`을 넣는다. `init_db()`를 쓰면 `orders`도 생기므로 `CREATE TABLE`을 직접 작성한다.
- `insert_order(product_id, quantity, status)` (`tests/test_database.py`): 주문을 직접 저장한다.

**파일 전체 실행 명령:** 각 주기의 GREEN에서 해당 테스트가 통과한 뒤 실행한다.

```powershell
uv run --locked python -m pytest tests/test_database.py -q
```

- [x] **1. 기준 상태 확인**

  이 문서의 상태를 `구현 진행 중`으로 갱신한다.
  개발 서버가 꺼져 있는지 확인하고 전체 검증을 실행한다.
  예상: Ruff 두 검사 통과, `118 passed`

### 주기 1-1: 외래 키 활성화

- [x] **2. RED:** `test_connect_enables_foreign_keys_on_every_connection` (1건)
  - 검증: 연결을 두 번 새로 열어 읽은 `PRAGMA foreign_keys`가 `[1, 1]`
  - 검출: 설정 누락, 첫 연결에만 적용
  - 예상: `1 failed`. SQLite 기본값 때문에 `[0, 0] != [1, 1]`

  ```powershell
  uv run --locked python -m pytest tests/test_database.py -q -k "foreign_keys"
  ```

- [x] **3. GREEN:** `connect()`에서 `yield` 전에 `PRAGMA foreign_keys = ON`을 실행한다. 예상: 해당 테스트 `1 passed`, 파일 전체 `10 passed`

### 주기 1-2: 테이블, 제약, 기존 DB 반영

- [x] **4. RED:** 다음 11건

  | 테스트 | 핵심 검증 | 검출하는 잘못된 구현 | 건수 |
  |---|---|---|---:|
  | `test_orders_rejects_unknown_product` | 상품 1만 있을 때 상품 2의 주문은 `FOREIGN KEY constraint failed`, 기록 0건 | 외래 키 누락 | 1 |
  | `test_orders_rejects_invalid_quantity` | `0`, `-1`, `1.5`는 `CHECK constraint failed`, 기록 0건 | 수량 제약 누락 | 3 |
  | `test_orders_rejects_unknown_status` | `"shipped"`는 `CHECK constraint failed`, 기록 0건 | 상태 제약 누락 | 1 |
  | `test_orders_requires_status` | 상태를 생략하면 `NOT NULL constraint failed: orders.status`, 기록 0건 | 의도하지 않은 기본값 | 1 |
  | `test_orders_accepts_defined_status` | `completed`, `cancelled` 저장 성공 | 주문 완료만 허용 | 2 |
  | `test_init_db_adds_orders_to_existing_database` | `legacy_database`는 재고 0과 0, `stock_database`는 7과 0. 상품의 모든 필드 유지, 주문 0건 | 기존 DB에서 테이블 누락, 데이터 손실 | 2 |
  | `test_init_db_preserves_existing_orders` | 재고 7과 주문 1건을 저장하고 `init_db()`를 재실행해도 모든 값 유지 | 테이블 재생성, 재고 초기화 | 1 |

  거부 테스트는 모두 `sqlite3.IntegrityError`와 위 메시지를 확인한다.

  ```powershell
  uv run --locked python -m pytest tests/test_database.py -q -k "orders"
  ```

  예상: `11 failed`. 모두 `sqlite3.OperationalError: no such table: orders`

- [x] **5. GREEN:** `init_db()`의 `products` 처리 뒤에 [명세 4장](spec.md#4-저장-구조와-처리-순서)의 `CREATE TABLE`을 추가한다. 예상: 해당 테스트 `11 passed`, 파일 전체 `21 passed`

### Task 1 완료

- [x] **6. REFACTOR와 전체 검증:** 실제 중복이 있을 때만 정리한다. 예상: Ruff 두 검사 통과, `130 passed`
- [x] **7. 기록, 보고, 중단:** 진행 기록에 실제 결과를 적고 보고한 뒤 중단한다.
  커밋 제안: `feat: 주문 테이블 추가 및 외래 키 검사 활성화`

---

## Task 2: 주문 생성 API

**파일**
- 수정: `app/main.py`
- 생성: `tests/test_orders.py`

**인터페이스**
- 사용: `connect()`, `orders`, `SQLITE_MAX_INTEGER`, `legacy_database`, `stock_database`
- 재사용: `raise_stock_update_error(connection: sqlite3.Connection, product_id: int, conflict_detail: str) -> NoReturn`
- 제공
  - `MAX_REQUEST_QUANTITY = 1_000_000`
  - `OrderCreate(product_id: int, quantity: int)`
  - `OrderCreateResponse(id: int, product_id: int, quantity: int, status: Literal["completed"])`
  - `create_order(order: OrderCreate) -> OrderCreateResponse`

**테스트 준비 코드** (`tests/test_orders.py`, 처음 필요한 주기에서 추가)
- fixture `product`: API로 `키보드`를 등록하고 응답 본문을 반환
- `set_stock(product_id, stock)`, `get_stock(product_id)`: 새 연결로 재고를 설정하고 조회
- `get_orders()`: 새 연결로 전체 주문을 `(id, product_id, quantity, status)` 목록으로 반환

**실행 명령:** RED와 GREEN은 `-k`로 해당 테스트만, 주기의 끝은 파일 전체를 실행한다.

```powershell
uv run --locked python -m pytest tests/test_orders.py -q -k "<테스트 이름>"
uv run --locked python -m pytest tests/test_orders.py -q
```

- [x] **1. 준비 REFACTOR:** `MAX_STOCK_QUANTITY`를 `MAX_REQUEST_QUANTITY`로 바꾸고, 입고·출고·주문에 공통으로 적용하는 실습용 정책이며 실제 업무 기준이 아님을 주석에 적는다. 전체 검증 예상: Ruff 두 검사 통과, `130 passed`

### 주기 2-1: 기본 주문

- [x] **2. RED:** `test_create_order_records_order_and_decreases_stock` (1건)
  - 검증: 재고 10에서 3개 주문 → 201, 응답 전체 필드, 응답과 같은 주문 기록 1건, 재고 7
  - 검출: 차감, 저장, 커밋 누락
  - 예상: `1 failed`. 경로가 없어 `404 != 201`
- [x] **3. GREEN:** 기본 `int` 입력으로 `UPDATE`와 `INSERT`를 `connect()` 블록 하나에서 순서대로 실행하고 응답은 블록 뒤에 만든다. 재고 조건과 갱신 실패 처리는 아직 넣지 않는다. 예상: `1 passed`
- [x] **4. 확인 테스트:** 다음 9건을 추가한다. 예상: 파일 전체 `10 passed`

  | 테스트 | 핵심 검증 | 검출하는 잘못된 구현 | 건수 |
  |---|---|---|---:|
  | `test_create_order_can_empty_stock` | 재고 10에서 10개 → 0 | 주기 2-3에서 추가할 조건을 `>`로 작성 | 1 |
  | `test_create_order_accepts_quantity_boundary` | 재고 1,000,000에서 1개 → 999,999, 1,000,000개 → 0 | 경계값 거부 | 2 |
  | `test_create_order_changes_only_requested_product` | 재고 20과 10인 두 상품 중 두 번째만 3개 주문 → 20과 7, 기록의 상품 ID 일치 | `WHERE` 누락, 주문 ID와 상품 ID 혼동 | 1 |
  | `test_create_order_accumulates` | 재고 10에서 3개, 2개 주문 → 7, 5. ID가 다른 기록 2건 | 고정값 차감, 주문 덮어쓰기 | 1 |
  | `test_create_order_accepts_max_product_id` | 상품 ID `2**63 - 1` 주문 성공, 재고와 기록 일치 | 상품 ID 상한 오류 | 1 |
  | `test_create_order_ignores_extra_fields` | `status: "cancelled"`를 포함해 3개 주문 → 201, 응답과 DB는 `completed`, 재고 10에서 7, 기록 1건 | 요청 상태 저장, 추가 필드 거부 | 1 |
  | `test_create_order_on_existing_database` | 앱 시작 → 상품 1에 10개 입고 → 3개 주문. `legacy_database`는 재고 7, `stock_database`는 14 | 기존 DB에서 주문 불가 | 2 |

### 주기 2-2: 입력 검증

- [x] **5. RED:** 다음 19건. 재고를 2,000,000으로 설정하고 422, 오류 위치, 재고 유지, 주문 0건을 확인한다.

  | 테스트 | 입력 | 오류 위치 | 예상 |
  |---|---|---|---|
  | `test_create_order_rejects_invalid_quantity` (10건) | 누락, `null`, `"10"`, `10.0`, `1.5`, `true`, `0`, `-1`, `1_000_001`, `10**30` | `["body", "quantity"]` | `7 failed, 3 passed` |
  | `test_create_order_rejects_invalid_product_id` (9건) | 누락, `null`, `"1"`, `1.0`, `1.5`, `true`, `0`, `-1`, `2**63` | `["body", "product_id"]` | `6 failed, 3 passed` |

  - 검출: 자동 형 변환, 범위 검증 누락
  - 상품 ID 테스트는 형 변환된 값이 실제 상품을 가리키도록 `product["id"] == 1`을 먼저 확인한다.
  - 예상 실패 원인
    - 문자열, `10.0`, `1.0`, `true`, `1_000_001`: 201 반환
    - 수량 `0`, `-1`: `orders`의 `CHECK` 위반
    - 상품 ID `0`, `-1`: 외래 키 위반
    - `10**30`, `2**63`: `OverflowError`
  - 누락, `null`, `1.5`는 기본 `int`에서도 거부되어 처음부터 통과한다.

- [x] **6. GREEN:** 두 필드에 `strict=True`, `ge=1`을 적용하고 상한은 각각 `SQLITE_MAX_INTEGER`, `MAX_REQUEST_QUANTITY`로 둔다. 예상: 해당 테스트 `19 passed`, 파일 전체 `29 passed`
- [x] **7. 확인 테스트:** 다음 5건을 추가하고 재고 유지와 주문 0건도 확인한다. 예상: 파일 전체 `34 passed`

  | 테스트 | 핵심 검증 | 검출하는 잘못된 구현 | 건수 |
  |---|---|---|---:|
  | `test_create_order_rejects_unserializable_input` | 두 필드의 `1e309` → 422와 해당 필드 위치. `raise_server_exceptions=False` 사용 | 직렬화 실패로 500 | 2 |
  | `test_create_order_returns_400_above_int_digit_limit` | 두 필드에서 정수 변환 제한을 1자리 초과 → 400과 기존 본문 | 해석 오류 계약 변경 | 2 |
  | `test_create_order_returns_422_for_json_syntax_error` | 422, 오류 유형 `json_invalid` | 구문 오류 처리 변경 | 1 |

### 주기 2-3: 재고 부족과 없는 상품

기존 `raise_stock_update_error()`가 404와 409를 함께 구분하므로 한 주기로 묶는다.

- [x] **8. RED:** 다음 4건. 예상: `4 failed`

  | 테스트 | 핵심 검증 | 검출하는 잘못된 구현 | 예상 실패 원인 | 건수 |
  |---|---|---|---|---:|
  | `test_create_order_rejects_exceeding_stock` | 재고 10에서 11개, 재고 0에서 1개 → 409, 본문 `{"detail": "Insufficient stock"}`, 재고 유지, 주문 0건 | 재고 검사 누락, 거부된 주문 기록 | `products`의 `CHECK` 위반 | 2 |
  | `test_create_order_rejection_preserves_existing_order` | 재고 10에서 3개 성공 후 8개는 409. 재고 7, 기존 주문 1건의 모든 필드 유지, 추가 기록 없음 | 기존 주문 훼손, 최초 재고와 비교 | `products`의 `CHECK` 위반 | 1 |
  | `test_create_order_product_not_found` | 재고 7인 상품만 있을 때 다음 ID 주문 → 404, 본문 `{"detail": "Product not found"}`, 재고 7, 주문 0건 | 외래 키 오류로 500 | 외래 키 위반 | 1 |

- [x] **9. GREEN:** `UPDATE`에 `stock >= :quantity`를 추가한다. 반환된 행이 없으면 `INSERT` 전에 `raise_stock_update_error(connection, order.product_id, "Insufficient stock")`를 호출한다. 예상: 해당 테스트 `4 passed`, 파일 전체 `38 passed`
- [x] **10. 확인 테스트:** `test_create_order_validates_input_before_product` (1건)
  - 준비: 재고 7인 상품만 등록한다.
  - 요청: 다음 상품 ID와 수량 `-1`
  - 검증: 422, 오류 1건, 위치 `["body", "quantity"]`, 기존 재고 7, 주문 0건
  - 검출: 상품을 먼저 조회해 404를 반환
  - 예상: 처음부터 통과, 파일 전체 `39 passed`

### 주기 2-4: 저장 실패와 롤백

**목적:** 재고가 차감된 뒤 주문 저장이 실패했을 때 차감이 롤백되는지 검증한다.

- [x] **11. 확인 테스트:** `test_create_order_rolls_back_when_insert_fails` (1건)

  재고를 10으로 설정하고 임시 DB에 다음 트리거를 만든 뒤 3개를 주문한다.

  ```sql
  CREATE TRIGGER fail_order_insert BEFORE INSERT ON orders
  BEGIN
      SELECT RAISE(ABORT, 'forced order failure')
      FROM products
      WHERE id = NEW.product_id AND stock = 7;
  END
  ```

  재고가 7이 아니면 `RAISE`가 실행되지 않는다. 따라서 고유 메시지는 차감된 재고가 보이는 상태에서 저장이 실패했다는 근거가 된다.

  | 요청 | 응답 검증 | DB 검증 (새 연결) |
  |---|---|---|
  | 1. 기본 `client` | `sqlite3.IntegrityError`, 메시지 `forced order failure` | 재고 10, 주문 0건 |
  | 2. `raise_server_exceptions=False` | 500, 본문 `Internal Server Error` | 재고 10, 주문 0건 |

  | 검출하는 잘못된 구현 | 실패하는 지점 |
  |---|---|
  | `INSERT`를 `UPDATE`보다 먼저 실행 | 트리거가 작동하지 않아 요청 1에서 예상한 예외가 없음 |
  | 재고 차감 누락 또는 차감량 오류 | 위와 같음 |
  | 재고 차감을 먼저 커밋 | 요청 1 이후 재고가 7 |
  | 예외를 삼키고 성공 처리 | 요청 1에서 예외가 없음 |

  예상: 파일 전체 `40 passed`. `connect()`가 이미 롤백하므로 처음부터 통과한다.

### Task 2 완료

- [x] **12. REFACTOR와 전체 검증:** 차감 SQL은 출고와 합치지 않는다. 예상: Ruff 두 검사 통과, `170 passed`

  다음은 테스트로 찾기 어려우므로 코드로 확인한다.
  - 재고 검사와 차감이 `UPDATE` 한 문장인가
  - 커밋 예외를 삼키는 코드가 없는가

- [x] **13. 기록, 보고, 중단:** 진행 기록에 실제 결과를 적고 보고한 뒤 중단한다.
  커밋 제안: `feat: 주문 생성 API 구현` (본문에 상수 이름을 바꾼 이유 포함)

---

## Task 3: OpenAPI와 README

**파일**
- 수정: `app/main.py`, `tests/test_openapi.py`, `README.md`

**인터페이스**
- 사용: `create_order`, `OrderCreateResponse`, `error_response()`, `BODY_PARSE_ERROR`, `PRODUCT_NOT_FOUND`

- [x] **1. 테스트 작성:** 기존 기대값은 유지하고 6건을 추가한다.

  | 테스트 | 핵심 검증 | 구분 | 검출하는 잘못된 구현 | 건수 |
  |---|---|---|---|---:|
  | `test_openapi_status_codes` | `/orders`가 201, 400, 404, 409, 422 표시 | RED | 상태 코드 누락 | 1 |
  | `test_openapi_error_response` | 400, 404, 409의 설명, 예시, 모델 | RED | 오류 명세 누락, 출고 설명 재사용 | 3 |
  | `test_openapi_order_success_and_validation_responses` | 201은 `OrderCreateResponse`, 422는 기존 형식 | 확인 | 응답 모델 오류 | 1 |
  | `test_openapi_order_status_allows_only_completed` | `OrderCreateResponse.status`의 허용 값이 `["completed"]` | 확인 | `str`이나 두 상태 허용 | 1 |

  - 409 설명은 `주문 수량이 현재 재고를 초과함`이다.
  - 상태 테스트는 `const`와 `enum` 중 어느 형식이든 허용 값을 꺼내 비교한다. 실제 표시 형식은 미리 가정하지 않는다.

- [x] **2. RED 확인**

  ```powershell
  uv run --locked python -m pytest tests/test_openapi.py -q
  ```

  예상: `4 failed, 21 passed`. 실패 4건은 모두 `responses` 선언이 없기 때문이다.

- [x] **3. GREEN:** `/orders`의 `responses`에 400, 404, 409를 선언하고 기존 `BODY_PARSE_ERROR`와 `PRODUCT_NOT_FOUND`를 재사용한다. 예상: 2번 명령에서 `25 passed`
- [x] **4. `README.md` 수정**
  - 구현 상태, API 표, 요청과 응답 예시, 오류 조건
  - 거부와 롤백 시 데이터 유지, 500이나 연결 종료 후 재시도의 중복 위험
  - `orders` 자동 생성과 최초 실행 전 백업 안내
  - 프로젝트 구조에 `tests/test_orders.py`, `.scratch/order-creation/` 추가
- [x] **5. 전체 검증과 자체 검토:** README, 명세, 코드를 대조한다. 예상: Ruff 두 검사 통과, `176 passed`
- [x] **6. 기록, 보고, 중단:** 커밋을 둘로 나눌 것을 제안한다.
  - `app/main.py`, `tests/test_openapi.py`: `docs(api): 주문 생성 오류 응답을 OpenAPI에 추가`
  - `README.md`, `plan.md`: `docs: 주문 생성 API 문서화`

---

## 독립 교차 검토

Task 3 완료 후 진행한다.

- [x] **1. 요청문 작성:** Agent가 대화창에 작성한다. 허용 작업을 명시하고 자체 검토 결론, 테스트 결과, 진행 기록은 제외한다.
- [x] **2. 검토 실행:** 사용자가 Task 1 시작 전 커밋부터의 변경 내용을 추출해 다른 도구의 새 세션에 전달한다.
- [x] **3. 지적 검증:** 사용자가 `receiving-code-review`를 호출하면 Agent가 코드와 명세에 대조해 `수정 필요`, `보류`, `해당 없음`과 근거를 보고한다.
- [x] **4. 승인된 수정:** 동작 결함은 재현 테스트의 RED부터 시작하고 수정 후 전체 검증을 실행한다. API 계약, DB 구조, 트랜잭션이 바뀌면 다시 교차 검토한다.

**검토 요청 항목:** 명세와 API 계약 일치, 원자성, 외래 키, 404·409 구분, 기존 DB와 데이터 보존, 테스트가 놓친 결함, 기존 기능 영향, 범위를 벗어난 변경.

커밋 제안(수정이 있을 때): `fix: 교차 검토에서 확인한 <결함> 수정`

### 정상 구현 검증 커밋

교차 검토와 전체 검증을 마친 코드를 나타내는 커밋이다.

- [x] **5. 전체 검증:** `수정 필요` 항목이 없는지 확인하고 새로 실행한다. 예상: Ruff 두 검사 통과, `176 passed`. 교차 검토에서 추가한 테스트가 있으면 그만큼 늘어난다.
- [x] **6. 기록, 보고, 중단:** `spec.md`의 상태를 `구현 및 독립 교차 검토 완료`로, 이 문서의 상태를 `실습용 DB 반영 대기`로 갱신한다. 사용자가 커밋하고 해시를 전달한다. 해시는 승인 단계 A의 결과와 함께 기록한다.
  커밋 제안: `docs: 교차 검토 및 정상 구현 검증 결과 기록`

---

## 승인 단계 A: 실습용 DB 백업과 최초 반영

**정상 구현 검증 커밋을 확보한 뒤 별도 승인을 받아야 시작한다.** DB 확인과 백업에 필요한 일회성 명령도 이때 승인받는다.

- [x] **1. 사전 확인 (Agent):** 서버가 꺼져 있고 `inventory.backup-05.db`가 없는지 확인한다. 원본을 `mode=ro`로 열어 `orders`가 없는지 확인한다. 하나라도 다르면 중단하고 보고한다.
- [x] **2. 백업 (Agent):** 원본을 `mode=ro`로 열고 `sqlite3.Connection.backup()`으로 `inventory.backup-05.db`에 복사한다. 스크립트 파일은 만들지 않는다. 기존 `inventory.backup.db`는 변경하지 않는다.
- [x] **3. 백업 검증 (Agent):** `PRAGMA integrity_check`가 `ok`이고 테이블 구조와 상품 전체의 `id`, `name`, `stock`이 원본과 같은지 확인한다. 다르면 중단한다.
- [x] **4. 최초 반영 (사용자):** 서버를 시작해 `/docs`와 기존 상품 조회를 확인한 뒤 종료한다. **주문 요청은 보내지 않는다.**

  ```powershell
  uv run --locked uvicorn app.main:app --port 8002
  ```

- [x] **5. 반영 검증 (Agent):** 원본을 읽기 전용으로 열어 `integrity_check`, 상품의 `id`, `name`, `stock`이 백업과 같은지, `orders`의 구조가 명세와 같고 0건인지 확인한다.
- [x] **6. 기록, 보고, 중단:** 정상 구현 검증 커밋의 해시도 함께 기록하고 이 문서의 상태를 `구현 작업 완료`로 갱신한다. `spec.md`는 변경하지 않는다.
  커밋 제안: `docs: 실습용 DB 백업과 주문 테이블 반영 결과 기록`

문제가 생기면 멈추고 보고한다. 백업 복원은 원본을 덮어쓰므로 별도 승인을 받는다.
DB 파일은 모두 Git 제외 대상이므로 커밋하지 않는다.

---

## 디버깅 실습 기준 커밋

실습 브랜치의 실제 분기점이다. 승인 단계 A의 결과를 커밋한 직후 확정한다.

| 구분 | 의미 | 확보 시점 |
|---|---|---|
| 정상 구현 검증 커밋 | 교차 검토와 전체 검증을 마친 코드 | 독립 교차 검토 완료 직후 |
| 디버깅 실습 기준 커밋 | 실습 브랜치의 분기점 | 승인 단계 A 결과를 커밋한 직후 |

- [x] **1. 두 커밋 비교 (사용자)**

  ```powershell
  git status --short
  git diff --name-only <정상 구현 검증 커밋> HEAD
  git diff --stat <정상 구현 검증 커밋> HEAD -- app tests pyproject.toml uv.lock
  git rev-parse --short HEAD
  ```

  | 명령 | 목적 | 예상 결과 |
  |---|---|---|
  | `git status` | 미커밋 변경 확인 | 출력 없음 |
  | `git diff --name-only` | 두 커밋 사이의 변경 파일 확인 | `.scratch/order-creation/plan.md`만 표시 |
  | `git diff --stat` | 구현, 테스트, 의존성 변경 확인 | 출력 없음 |
  | `git rev-parse` | 실습 기준 커밋 해시 확인 | 최신 커밋 해시 |

- [x] **2. 확정 (사용자):** 결과가 예상과 같으면 최신 커밋을 디버깅 실습 기준 커밋으로 지정하고 해시를 다음 세션에 전달한다.

구현이나 테스트가 바뀌었다면 실습 브랜치를 만들지 않는다. 변경을 검토하고 전체 검증을 다시 통과한 뒤 정상 구현 검증 커밋부터 새로 지정한다.

## 이후 단계

오류 준비와 디버깅은 이 계획에 포함하지 않고 별도 세션에서 진행한다.
`docs/05_debugging.md`와 `PLAN.md`는 디버깅까지 마친 뒤 별도 승인을 받아 작성한다.
디버깅 실습의 결과는 [05단계 학습 기록](../../docs/05_debugging.md)에 있다.

Superpowers 원본 절차와의 차이는 [재고 입출고 계획의 비교](../inventory-stock/plan.md#superpowers-원본-절차와-달라진-부분)와 같다. 문서 위치는 `.scratch/order-creation/`, 작업 브랜치는 `feat/order`다.

---

## 예상 테스트 건수

실행하지 않고 계산한 예측이다.

| 시점 | 해당 파일 | 전체 |
|---|---:|---:|
| 시작 전 (04단계 기록) | — | 118 |
| 주기 1-1 | `test_database.py` 10 | 119 |
| 주기 1-2, Task 1 완료 | `test_database.py` 21 | 130 |
| 주기 2-1 | `test_orders.py` 10 | 140 |
| 주기 2-2 | `test_orders.py` 34 | 164 |
| 주기 2-3 | `test_orders.py` 39 | 169 |
| 주기 2-4, Task 2 완료 | `test_orders.py` 40 | 170 |
| Task 3 완료 | `test_openapi.py` 25 | 176 |

신규 테스트는 Task 1에서 12건, Task 2에서 40건, Task 3에서 6건으로 총 58건이다.

---

## 진행 기록

실제로 실행한 결과만 적는다. 실행하지 않은 항목은 `미실행`으로 둔다.

- 설계와 계획 승인: 2026-12-30 (사용자)
- 계획 수립 시 기준 커밋: `ad2ae22` (사용자 제공)
- 구현 전 기준 커밋: `abe5ec2` (사용자 제공)
- Task 1 시작 전 기준 상태: 개발 서버 종료 확인, Ruff 두 검사 통과, `118 passed`
- Task 2 시작 전 기준 상태: Ruff 두 검사 통과, `130 passed`
- Task 3 시작 전 기준 상태: Ruff 두 검사 통과, `170 passed`
- 교차 검토 보완 전 기준 상태: Ruff 두 검사 통과, `176 passed`
- 정상 구현 검증 커밋: `a653a66` (사용자 제공)
- 디버깅 실습 기준 커밋: `7c370db` (사용자 확정)
- 두 기준 커밋 비교: `a653a66`과 `7c370db` 사이의 변경 파일은 `.scratch/order-creation/plan.md`뿐이며 구현, 테스트, 의존성 변경 없음. 작업 트리 깨끗함 (사용자 확인)

### 단계별 상태

| 단계 | 상태 | 실제 전체 검증 결과 | 사용자 커밋 |
|---|---|---|---|
| Task 1 | 완료 | Ruff 두 검사 통과, `130 passed` | `e31def4` |
| Task 2 | 완료 | Ruff 두 검사 통과, `170 passed` | `e413db6` |
| Task 3 | 완료 | Ruff 두 검사 통과, `176 passed` | `2bab32e`, `a98ac71` |
| 교차 검토 보완 | 완료 | Ruff 두 검사 통과, `178 passed` | `9bbd379`, `6ba5eb6` |
| 정상 구현 최종 검증 | 완료 | Ruff 두 검사 통과, `178 passed` | `a653a66` |
| 승인 단계 A | 완료 | 해당 없음 | `7c370db` (결과 기록) |
| 실습 기준 확정 | 완료 | 해당 없음 | `7c370db` (기준 커밋) |

### RED·GREEN 실제 결과

| 주기 | RED 결과와 실제 원인 | GREEN 결과 | 확인 테스트 결과 |
|---|---|---|---|
| 1-1 | `1 failed`. 외래 키 검사가 꺼져 있어 `[0, 0] != [1, 1]` | `1 passed`, 파일 전체 `10 passed` | 해당 없음 |
| 1-2 | `11 failed`. 모두 `sqlite3.OperationalError: no such table: orders` | `11 passed`, 파일 전체 `21 passed` | 해당 없음 |
| 2-1 | `1 failed`. 경로가 없어 `404 != 201` | `1 passed` | 9건 처음부터 통과, 파일 전체 `10 passed` |
| 2-2 수량 | `7 failed, 3 passed`. `"10"`, `10.0`, `true`, `1_000_001`은 201 반환. `0`, `-1`은 `orders`의 `CHECK` 위반. `10**30`은 `OverflowError` | 아래 행과 함께 `19 passed`, 파일 전체 `29 passed` | 아래 행에 기록 |
| 2-2 상품 ID | `6 failed, 3 passed`. `"1"`, `1.0`, `true`는 201 반환. `0`, `-1`은 외래 키 위반. `2**63`은 `OverflowError` | 위 행과 같음 | 5건 처음부터 통과, 파일 전체 `34 passed` |
| 2-3 | 4건을 나눠 실행해 모두 실패. 재고 초과 2건과 기존 주문 보존 1건은 `products`의 `CHECK` 위반, 없는 상품 1건은 외래 키 위반 | `4 passed`, 파일 전체 `38 passed` | 1건 처음부터 통과, 파일 전체 `39 passed` |
| 2-4 | 해당 없음 | 해당 없음 | 1건 처음부터 통과, 파일 전체 `40 passed` |
| Task 3 | `4 failed, 21 passed`. `responses` 선언이 없어 `/orders`에 400, 404, 409가 표시되지 않음 | 파일 전체 `25 passed` | 2건 처음부터 통과. `status`는 `const: "completed"`로 표시되며 `enum`은 없음 |

### 독립 교차 검토 결과

- 검토: Codex VS Code 확장의 새 세션에서 `abe5ec2` → `a98ac71`을 정적으로 검토
- 검토자 보고: 실제 결함 0건, 테스트 누락 5건, 개선 제안 2건, 추측 0건
- 검증: Claude Code가 `receiving-code-review`로 코드, 명세, 기존 테스트와 대조. 구현 결함은 확인되지 않아 `app/`은 변경하지 않음
- 최종 판단: 2026-12-30 (사용자)

| 지적 | 판단 | 근거 | 반영 |
|---|---|---|---|
| T-01 `product_id`의 `NOT NULL` | 수용 | 외래 키는 `NULL`을 거부하지 않아 제약이 빠져도 기존 테스트가 통과함. 수량의 `NULL`은 `CHECK`가 거부하고 상태는 기존 테스트가 있어 추가하지 않음 | 신규 `test_orders_requires_product_id` |
| T-02 DB의 수량 상한 | 수용 | 100만 상한은 API에서만 검증하기로 했으나 DB에 추가돼도 기존 테스트가 통과함 | 신규 `test_orders_accepts_quantity_above_api_limit` |
| T-03 응답의 정수 타입 | 수용 | `3 == 3.0`이므로 `id`와 `quantity`가 실수로 바뀌어도 통과함. `product_id`는 최대 ID 테스트로 이미 검출됨 | 기존 테스트 보강: 대표 정상 주문 1건의 실제 타입, OpenAPI의 필수 `integer` |
| T-04 422의 `input` 제외 | 부분 수용 | `input`이 `null`로 남아도 통과함. 일반 422는 기존 입출고 테스트가 공통 처리기를 검증함. 대체 응답의 전체 구조는 계속 고정하지 않음 | 기존 `test_create_order_rejects_unserializable_input` 보강 |
| T-05 주문 후 입출고 | 보류 | 현재 입출고 코드는 `orders`를 다루지 않음 | 08단계 주문 취소와 재고 복원 실습에서 통합 업무 흐름 검증을 재검토 |
| I-01 트랜잭션 제어 방식 명시 | 현행 유지 | 아래 참고 | 없음 |
| I-02 기존 구조 안내 | 부분 수용 | README에 기존 구조를 검사하지 않는다는 설명이 없었음. 최초 반영 전 확인은 승인 단계 A에 있어 반복하지 않음 | `README.md` 보완 |

**I-01 검토 근거:** 현재 연결은 Python 3.13 `sqlite3`의 기본 트랜잭션 방식에 의존한다. 향후 기본값이 바뀌면 기존 테스트가 실패할 것으로 판단하며, 이때 연결 설정을 다시 검토한다.

- 연결 직후 트랜잭션을 여는 방식: 외래 키 설정이 적용되지 않아 `test_connect_enables_foreign_keys_on_every_connection`이 실패
- 문장마다 자동 커밋하는 방식: 재고 차감이 먼저 확정되어 `test_create_order_rolls_back_when_insert_fails`가 실패

**보완 후 실제 결과:** 신규 2건과 보강한 기존 테스트는 모두 확인 테스트이며 처음부터 통과했다.

| 대상 | 결과 | 건수 변화 |
|---|---|---:|
| `test_database.py` | `23 passed` | +2 |
| `test_orders.py` | `40 passed` | 0 |
| `test_openapi.py` | `25 passed` | 0 |
| 전체 | Ruff 두 검사 통과, `178 passed` | +2 |

**미확인 사항**
- 추가한 검증이 잘못된 구현에서 실제로 실패하는지는 재현하지 않았다. 검출력과 I-01의 예상은 정적 분석에 근거한다.
- 동시 주문, 커밋 실패, 커밋 후 응답 실패는 테스트하지 않았다.
- `/docs` 화면과 실습용 DB 반영은 승인 단계 A에서 확인한다.

### 정상 구현 최종 검증 결과

- 일자: 2026-12-30
- 기준: `6ba5eb6`, 미커밋 변경 없음 (사용자 제공)
- 교차 검토 5번: 완료. 수정이 필요한 항목이 남아 있지 않고 아래 검증을 새로 실행해 통과함
- 교차 검토 6번: 완료. 두 문서의 상태를 갱신하고 사용자가 `a653a66`으로 커밋함

| 명령 | 실제 결과 |
|---|---|
| `uv run --locked ruff check .` | 정상 종료, `All checks passed!` |
| `uv run --locked ruff format --check .` | 정상 종료, `33 files already formatted` |
| `uv run --locked python -m pytest -q` | 정상 종료, `178 passed`, 실패와 경고 없음 |

| 명세 | 판단 | 근거 |
|---|---|---|
| 1장 목적과 업무 규칙 | 충족 | 주문 기록과 차감, 거부 시 재고 유지와 기록 0건을 테스트로 확인 |
| 2장 API 계약 | 충족 | 201, 400, 404, 409, 422, 500 응답과 OpenAPI 테스트 |
| 3장 입력 검증 | 충족 | 두 필드의 잘못된 값 19건과 경계값 테스트, 상수 주석 확인 |
| 4장 저장 구조 | 충족 | `CREATE TABLE`이 명세와 일치하고 DB 제약 테스트 통과 |
| 4장 트랜잭션 | 충족 | 롤백 테스트 통과. 조건부 `UPDATE` 한 문장, 예외를 삼키거나 중간에 커밋하는 코드가 없음을 코드로 확인 |
| 5장 기존 DB 반영 | 충족 | 이전 구조 두 가지와 재실행 시 데이터 보존 테스트. 실습용 DB의 백업과 반영은 승인 단계 A에서 진행 |
| 7장 검증 요구사항 | 충족 | 각 항목에 대응하는 테스트가 있으며 모두 통과 |

### 승인 단계 A 실제 결과

- 일자: 2026-12-30
- 1~3번은 Claude Code가 직접 실행했다. 4번은 사용자, 5번은 ChatGPT가 수행했으며 사용자가 전달한 결과를 기록했다.

| 단계 | 수행 주체 | 실제 결과 |
|---|---|---|
| 1. 사전 확인 | Claude Code | 포트 8002와 관련 서버 프로세스 없음. `inventory.backup-05.db` 없음. 원본은 8,192바이트, `integrity_check` `ok`, `products`에 `stock` 있음, `orders` 없음, 상품 1건 `(1, 'string', 0)` |
| 2. 백업 | Claude Code | 원본을 `mode=ro`로 열고 배타적 생성 방식으로 `inventory.backup-05.db`를 만든 뒤 `sqlite3.Connection.backup()` 실행 |
| 3. 백업 검증 | Claude Code | 백업은 8,192바이트, `integrity_check` `ok`, `orders` 없음. 테이블 정의, 컬럼, 전체 상품과 저장 타입이 원본과 일치. 원본의 SHA-256, 크기, 수정 시각은 백업 전과 같음 |
| 4. 최초 반영 | 사용자 | 서버 정상 시작 및 종료. `GET /docs`와 `GET /openapi.json`은 200. `POST /orders`의 201, 400, 404, 409, 422와 오류 설명, 예시 확인. `GET /products/1`은 200, `{"id":1,"name":"string","stock":0}`. 상품 등록, 입출고, 주문 요청 없음 |
| 5. 반영 검증 | ChatGPT | 두 DB를 `mode=ro&immutable=1`로 확인. 원본 12,288바이트, 백업 8,192바이트. 모두 `integrity_check` `ok`, `foreign_key_check` 위반 0건. `products`의 정의, 컬럼, 데이터, 저장 타입 일치. `orders`는 원본에만 있고 구조가 명세와 일치하며 0건. 검증 전후 두 파일의 SHA-256, 크기, 수정 시각이 같고 부속 파일 없음 |

**미확인 사항:** 백업 파일로 실제 복원하는 과정은 시험하지 않았다.

### 판단과 계획 변경

| 단계 | 내용 | 이유 | 승인 여부 |
|---|---|---|---|
| Task 1 | `tests/test_database.py`에 fixture `new_database`와 `get_orders()` 추가 | 주문 테스트의 준비와 기록 확인이 반복됨. 기존 `product_id` fixture는 두 DB 구조로 실행되어 계획한 건수가 달라짐 | 계획 내 사소한 판단 |
| Task 1 | 계획에 명령이 없는 서버 종료 확인에 포트와 프로세스 조회를 1회 실행 | 1번 절차에 필요한 읽기 전용 확인임 | 사용자에게 보고 |
| Task 1 | 1-2의 RED 명령을 한 번 더 실행하고 출력에서 오류 줄만 집계 | 첫 출력이 잘려 11건의 실패 원인을 모두 확인할 수 없었음 | 사용자에게 보고 |
| Task 2 | 2-2와 2-3의 RED를 `-k` 조건으로 나눠 실행 | 예외 출력이 길어 잘리면 실패 원인을 모두 확인할 수 없음 | 계획 내 사소한 판단 |
| Task 2 | 2-4 이후 `ruff format --check`가 `app/main.py`의 줄바꿈 1곳에서 실패하여 직접 수정하고 전체 검증을 재실행 | 한 줄에 들어가는 함수 호출을 여러 줄로 작성함. 동작 변경 없음 | 계획 내 사소한 판단 |
| Task 3 | 상태 테스트에 정확한 형식을 비교하는 줄을 임시로 추가해 `25 passed`를 확인한 뒤 제거 | 유연한 비교는 통과해도 실제 표시 형식이 출력되지 않음 | 사용자에게 보고 |
| 승인 단계 A | 5번 반영 검증을 Claude Code 대신 ChatGPT가 수행 | 사용자가 독립 검증 결과를 전달함 | 사용자 결정 |
