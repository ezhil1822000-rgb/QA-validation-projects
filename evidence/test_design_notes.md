# Black-Box Test Design Notes (`src/csv\_validator.py`)

**Scope:** Black-box test design for `src/csv\_validator.py` using rules from `config/rules.json` (`age` 18–100 inclusive, `region` in `\["North", "South", "East", "West"]`, `required\_columns`) and `ALLOWED\_CHANNELS = \["app", "store", "online"]` (`domain\_check()` on `survey\_data\_messy.csv`).

\---

## 1\. Equivalence Partitioning (EP)

**Selected columns:**

* **Unordered column:** `channel` (`domain\_check()`, standardized via `.str.lower().str.strip()` against `\["app", "store", "online"]`).
* **Numeric column:** `age` (`rules\_validator()`, inclusive range `18` to `100` from `config/rules.json`).

|Field|Partition|Type|Expected Behavior|Test Value|
|-|-|-|-|-|
|`channel`|Allowed value (`"app"`, `"store"`, `"online"`, case/whitespace-insensitive)|Valid|Counted in `standardised\_counts`|`"Online"`|
|`channel`|Unrecognized non-null string (not in allowed list)|Invalid|Added to `invalid\_values`|`"email"`|
|`channel`|Null / missing (`NaN` / blank cell)|Invalid|Excluded from `invalid\_values`; counted in `null\_counts`|`None` (`NaN`)|
|`age`|In-range integer (`18 <= age <= 100`)|Valid|Passes `age` check in `valid\_mask`|`45`|
|`age`|Below minimum (`age < 18`)|Invalid|Fails `valid\_mask`; `respondent\_id` added to `failed\_records\_list`|`-5`|
|`age`|Above maximum (`age > 100`)|Invalid|Fails `valid\_mask`; `respondent\_id` added to `failed\_records\_list`|`150`|
|`age`|Null / missing (`NaN` / blank cell)|Invalid|Fails `valid\_mask`; `respondent\_id` added to `failed\_records\_list`|`None` (`NaN`)|
|`age`|Non-numeric string|Invalid|Fails numeric comparison / triggers type error or rejection|`"thirty"`|

* **100% EP coverage:** 3 test values for `channel` + 5 test values for `age` = **8 coverage items** (1 representative value per partition).

\---

## 2\. Boundary Value Analysis (BVA)

**Selected ordered numeric rule:** `age` in `rules\_validator()` (`minimum: 18`, `maximum: 100` inclusive in `config/rules.json`).

```text
Invalid (<= 17)   |   Valid (18 .. 100)   |   Invalid (>= 101)
          17  <---|---  18  ...  100  ----|---> 101
```

### 2-Value BVA

Tests each boundary value and its closest neighbor in the adjacent partition.

|Boundary|Below / Adjacent Invalid|On Boundary (Valid)|Above / Adjacent Invalid|
|-|-|-|-|
|Lower (`18`)|`17`|`18`|—|
|Upper (`100`)|—|`100`|`101`|

* **Exact test values:** `17`, `18`, `100`, `101`
* **Total coverage items (100% 2-value BVA):** **4**

### 3-Value BVA

Tests each boundary value and both of its immediate neighbors (one step below, on the boundary, one step above).

|Boundary|Neighbor Below|On Boundary|Neighbor Above|
|-|-|-|-|
|Lower (`18`)|`17` (Invalid)|`18` (Valid)|`19` (Valid)|
|Upper (`100`)|`99` (Valid)|`100` (Valid)|`101` (Invalid)|

* **Exact test values:** `17`, `18`, `19`, `99`, `100`, `101`
* **Total coverage items (100% 3-value BVA):** **6**

\---

## 3\. Decision Table Testing

**Target logic:** `run\_config\_validation()` combining `schema\_validator()`, `rules\_validator()`, and `passive\_rules\_validator()`.

**Conditions:**

* **C1 (`schema\_valid`):** All `required\_columns` are present (`schema\_payload\["Status"] == True`).
* **C2 (`age\_valid`):** Row has `18 <= age <= 100` (non-null).
* **C3 (`region\_valid`):** Row has `region` in `\["North", "South", "East", "West"]`.

When `schema\_valid` is `False`, `run\_config\_validation()` short-circuits to `passive\_rules\_validator()` without evaluating row-level `age` or `region` rules (`-` = don't care).

### Minimized Decision Table

|Conditions / Actions|R1|R2|R3|R4|R5|
|-|:-:|:-:|:-:|:-:|:-:|
|**C1:** `schema\_valid` (all required columns present)|T|T|T|T|F|
|**C2:** `age\_valid` (`18 <= age <= 100`)|T|T|F|F|—|
|**C3:** `region\_valid` (`North`/`South`/`East`/`West`)|T|F|T|F|—|
|**A1:** Run `rules\_validator()`|X|X|X|X||
|**A2:** Run `passive\_rules\_validator()` (skip row checks; `total\_records = None`)|||||X|
|**A3:** Accept row (not added to `failed\_records\_list`)|X|||||
|**A4:** Reject row (`passed = False`, add `respondent\_id` to `failed\_records\_list`)||X|X|X||
|**A5:** Populate `missing\_columns\_list` (`passed = False`)|||||X|

* **Feasible columns count:**

  * **Full table:** $2^3 = 8$ feasible columns (0 infeasible combinations, since all three conditions are independent).
  * **Minimized table:** **5 feasible columns** (R1–R5), because the 4 columns where `C1 = F` collapse into a single rule (R5). Exercising R1–R5 achieves **100% minimized decision table coverage**.

\---

## 4\. State Transition Testing (STT)

**Modeled lifecycle:** Config-driven validation job run (`run\_config\_validation()`).

**States (4):** `QUEUED`, `RUNNING`, `PASSED`, `FAILED`  
**Events (3):**

* `start\_run`: Pipeline begins loading config/CSV and running checks.
* `finish\_ok`: Schema is valid and `failed\_record\_count == 0` (`/ write payload.json`).
* `finish\_fail`: Schema is invalid or `failed\_record\_count > 0` (`/ write payload.json`).

### State Table

|Current State \\ Event|`start\_run`|`finish\_ok`|`finish\_fail`|
|-|-|-|-|
|**`QUEUED`**|`RUNNING`|— *(Invalid)*|— *(Invalid)*|
|**`RUNNING`**|— *(Invalid)*|`PASSED`|`FAILED`|
|**`PASSED`**|— *(Invalid)*|— *(Invalid)*|— *(Invalid)*|
|**`FAILED`**|— *(Invalid)*|— *(Invalid)*|— *(Invalid)*|

### 100% Valid Transitions Coverage (0-Switch Coverage)

There are **3 valid transitions** in the state table. The following 2 sequences exercise every valid transition (and every state) at least once:

1. **TC-STT-V1 (Pass path):** `QUEUED` -->{start\_run}`RUNNING` -->{finish\_ok}`PASSED`
2. **TC-STT-V2 (Fail path):** `QUEUED` -->{start\_run}`RUNNING` -->{finish\_fail}`FAILED`

### Invalid Transition Test Cases

Each test case attempts **exactly 1 invalid transition** to avoid defect masking:

1. **TC-STT-I1 (Finish before starting):**

   * **Precondition:** Job is in state `QUEUED`.
   * **Invalid Event:** Trigger `finish\_ok`.
   * **Expected Result:** Transition is rejected; job remains in `QUEUED` (no report written).
2. **TC-STT-I2 (Restart a completed job):**

   * **Precondition:** Job has completed via `QUEUED`--> `RUNNING` -->`PASSED`.
   * **Invalid Event:** Trigger `start\_run` while in `PASSED`.
   * **Expected Result:** Transition is rejected; job remains in `PASSED`.

