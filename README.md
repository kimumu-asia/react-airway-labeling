# 의료 영상 분석에서의 Reasoning과 Acting의 결합 효과 검증

**흉부 CT 기도 라벨링 오류의 진단·복구 과제에서 ReAct, Act-only, CoT, CoT-SC 비교**

## Abstract

ReAct([Yao 외, ICLR 2023](https://arxiv.org/abs/2210.03629))는 언어 모델이 문제를 풀 때 추론을 글로 적는 reasoning과 도구로 정보를 확인하는 acting을 번갈아 수행하게 하는 프롬프트 방법임. 이 논문은 둘을 함께 수행하면 한쪽만 수행할 때보다 우수하다고 보고함. 본 프로젝트는 이 비교를 흉부 CT 기도 분석 과제에 적용함. 과제는 기도 라벨링 결과에 주입된 결함 하나의 원인을 찾고, 가능한 경우 복구하는 것임. 데이터, 모델(gemma4:31b), 도구는 고정하고 프롬프트 방식만 ReAct, Act-only, CoT, CoT-SC 네 가지로 변경함. 이 네 가지를 통틀어 **baseline**으로 표기함. 시험 284문제 중 ReAct 192, Act-only 192, CoT-SC 183, CoT 171문제 성공. 도구를 쓰는 두 baseline이 도구 없는 CoT보다 유의하게 높았음(p ≈ 0.01~0.02). 반면 ReAct와 Act-only는 성공 수가 같아, reasoning을 추가한 효과는 확인되지 않음. CoT-SC의 다수결은 CoT보다 12문제 높았으나(p ≈ 0.07) 토큰은 약 20배 사용함. 가짜 가지 결함은 네 baseline 모두 성공률이 절반 미만으로 가장 어려웠음.

![Figure 1](figures/results.png)

**Figure 1.** baseline별 성공률. 왼쪽은 시험 284문제 전체, 나머지는 결함 종류별 결과. 막대 위 숫자는 성공률, 막대 안 숫자는 맞힌 문제 수. 도구를 쓰지 않는 CoT·CoT-SC는 회색, 도구를 쓰는 Act-only는 연한 파란색, ReAct는 진한 파란색. ReAct와 Act-only는 전체 성공률이 같고, 가짜 가지(spurious branch)는 모든 baseline에서 가장 낮음.

## 1. Introduction

**필요성**

- 흉부 CT에서 기도를 세그멘테이션하고 가지마다 해부학적 이름을 붙이면, 가지별 굵기 같은 정량 지표를 얻을 수 있음
- 이 작업을 사람이 직접 하면 부담이 큼. 수작업 주석은 "time-consuming, error-prone, and requires a high level of clinical skills" [2]
- 자동 세그멘테이션은 이 부담을 줄이지만 결과에 오류가 남음
  - 누출(leakage): 흐릿한 기도 벽을 넘어 주변 폐 조직으로 번짐. 작은 가지나 병변 주변에서 주로 발생 [2]
  - 끊김(breakage): 결과가 중간에 끊어짐. 원인은 "low contrast, complex topological structures, and imaging noise" [2]
  - 말단 가지 누락: 작고 벽이 얇은 가지는 검출하지 못하는 경우가 많음 [2][3]
- 기도는 크기와 방향이 다른 가지가 복잡하게 분기하는 3차원 구조라 모든 가지를 빠짐없이 찾기 어려움 [3]. 병변이 있는 환자는 기도 구조 자체가 달라져 더 어려움 [3]
- 세그멘테이션이 틀리면 그 위에서 붙이는 가지 이름도 어긋남. 결국 사람이 결과를 다시 확인하고 고쳐야 함

**이 프로젝트의 질문**

- 언어 모델 에이전트가 이런 오류의 원인을 스스로 진단하고, 고칠 수 있는 것은 고치고, 고칠 수 없는 것은 사람에게 넘긴다면 확인 부담을 줄일 수 있음
- 이때 에이전트에게 일을 시키는 프롬프트 방식이 결과에 얼마나 영향을 주는가
- ReAct 논문 [1]은 질의응답과 의사결정 과제에서 reasoning과 acting의 결합이 유효하다고 보고. 같은 결과가 이 과제에서도 성립하는지 확인

**방법과 범위**

- 논문의 비교 설계를 그대로 적용. 같은 풀이 예시에서 요소만 제거해 baseline 네 가지 구성
- 논문 리뷰의 후속 팀 프로젝트. 프롬프트 방식만 변경하고 데이터, 모델, 도구는 고정
- 실제 임상 데이터의 오류가 아니라, 정상 결과에 일부러 주입한 결함으로 평가

## 2. Background

### 2.1 ReAct

[*ReAct: Synergizing Reasoning and Acting in Language Models*](https://arxiv.org/abs/2210.03629) (Yao 외, ICLR 2023)

언어 모델이 **reasoning**과 **acting**을 번갈아 하게 하는 방법 제안

1. **Reasoning (thought)**: 지금 알게 된 것과 다음에 볼 것을 글로 기록
2. **Acting (action)**: 도구로 실제 확인, 그 결과(**observation**)를 수신

### 2.2 Baselines in the Paper

논문이 비교한 baseline (3.2절)

| baseline | 논문 설명 (원문) | 풀이 |
|---|---|---|
| ReAct | "each trajectory consists of multiple thought-action-observation steps" | 생각, 행동, 관찰을 반복 |
| Act-only | "Acting-only prompt (Act), which removes thoughts in ReAct trajectories" | ReAct에서 생각을 제거 |
| CoT | "Chain-of-thought prompting (CoT) ..., which removes actions and observations" | 행동과 관찰을 제거, 추론만 수행 |
| CoT-SC | "sampling 21 CoT trajectories with decoding temperature 0.7 ... and adopting the majority answer" | CoT를 여러 번 추출 후 다수결 |

### 2.3 Differences from the Paper

| | ReAct 논문 | 이 프로젝트 |
|---|---|---|
| 과제 | 위키백과 기반 질의응답 등 | 기도 라벨 결함 탐지와 복구 |
| 도구 | 검색, 찾기, 종료 (3개) | 표 조회, 영상 확인, 수정 등 (9개) |
| 모델 | 대형 상용 모델 | 공개 모델 gemma4:31b (로컬 실행) |
| 예시 수 | 3~6개 | 3개 |
| CoT-SC 반복 수 | 21회 | 21회 (동일) |
| 답 형식 | 자유 텍스트 | JSON |

## 3. Method

![Figure 2](figures/architecture_b.png)

**Figure 2.** Experimental design. 같은 결함 문제와 같은 공통 프롬프트에서 baseline 블록만 바꿔 네 가지 방식 실행. 실선은 ReAct와 Act-only의 반복(action → observation, 최대 20단계). 점선은 CoT와 CoT-SC: 도구를 쓰지 않고 답만 냄. 같은 기준으로 채점하기 위해 코드가 그 답을 사례에 적용(수정 1회 + 종료). 모든 결과는 같은 세 기준으로 채점.

### 3.1 Task

기도는 나무처럼 분기하며, 가지마다 해부학적 이름이 있음

1. 흉부 CT에서 기도를 세그멘테이션하고 가지마다 이름을 라벨링한 결과 준비
   (공개 도구 [AirMorph](https://github.com/EndoluminalSurgicalVision-IMR/AirMorph) 사용)
2. 이 결과에 **결함 하나**를 주입. 특정 가지의 값이 소실
3. 모델에 질의: "이 가지의 값이 없는 원인을 찾고, 복구 가능하면 복구"

주입한 결함 3종

| 결함 종류 | 내용 | 올바른 대처 |
|---|---|---|
| 라벨 누락 | 가지는 정상, 라벨만 빠지거나 틀림 | 라벨 복구 |
| 가짜 가지 | 실제로 없는 잔가지가 끼어들어 라벨링이 어긋남 | 라벨 복구, 원인을 가짜 가지(프롬프트의 원인 이름 `spurious_structure`)로 답변 |
| 세그멘테이션 누락 | 가지 자체가 세그멘테이션 결과에서 빠짐 | 수정 없이 사람 검토 요청 |

결함이 없는 문제(대조)도 포함. 정답은 "문제 없음"

### 3.2 Baselines

- 프롬프트 = **공통 부분 + 블록(block)**
- 블록: baseline마다 달라지는 부분. 답 형식과 풀이 예시 3개만 포함 (라벨 누락, 가짜 가지, 세그멘테이션 누락 각 1개)
- 공통 부분은 네 baseline이 완전히 동일. 결과 차이를 baseline 차이로 해석하기 위함

| 파일 | 내용 |
|---|---|
| `prompts/common.md` | 공통 부분: 과제 설명, 원인 종류, 규칙 |
| `prompts/block_react.md` | ReAct용: 생각 + 행동을 함께 답변 |
| `prompts/block_act.md` | Act-only용: 행동만 답변 |
| `prompts/block_cot.md` | CoT, CoT-SC용: 추론 후 한 번에 답변 |

풀이 예시는 논문과 같은 방식으로 구성. 사람이 쓴 같은 풀이에서 요소만 제거

- ReAct 예시: 생각 + 행동 + 도구 결과
- Act-only 예시: 행동 + 도구 결과 (생각 제거)
- CoT 예시: 생각만 (행동과 도구 결과 제거)

CoT와 CoT-SC는 도구 사용 불가. 라벨 표와 가지 목록을 텍스트로 정리한 요약을 입력으로 수신. CT 영상 정보는 미제공

### 3.3 Tools

ReAct와 Act-only가 같은 도구 9개 사용. 코드는 `tools/env.py`

| 도구 | 기능 |
|---|---|
| `rename_table` | 라벨 표 전체 조회 |
| `value` | 가지의 값 존재 여부 조회 |
| `children` | 한 노드에서 시작하는 가지 조회 |
| `parent_link` | 한 노드로 들어오는 가지 조회 |
| `mask_check` | 가지가 기도 마스크 안에 있는지 영상으로 확인 |
| `ct_check` | 근처 CT에 세그멘테이션되지 않은 기도가 있는지 확인 |
| `set_rename` | 라벨 한 줄 수정 |
| `verify` | 수정 후 이상 여부 점검 |
| `finish` | 원인과 대처를 답하고 종료 |

### 3.4 Procedure

코드는 `run.py`

- **ReAct, Act-only**: 모델이 도구 선택 → 도구 결과 반환 → 다시 선택. 종료까지 반복 (최대 20단계)
- **CoT**: 요약을 주고 답 1회 수신
- **CoT-SC**: 같은 요약으로 답 21회 수신 후 다수결

## 4. Experimental Setup

- **Dataset**: 공개 흉부 CT 데이터셋 [AeroPath](https://github.com/raidionics/AeroPath) (27명)
  - 개발 자료: 5명, 65문제. 예시로 쓴 3문제 제외 후 62문제. 프롬프트와 예시를 만들 때 참고한 자료
  - 시험 자료: 22명, 284문제. 프롬프트를 만들 때 보지 않은 자료. **주 결과는 시험 자료 기준**
- **Model**: gemma4:31b, 로컬 실행, temperature 0 (CoT-SC만 0.7). 유료 서비스와 인증 키 미사용
- **Metric**: 성공률. 성공 기준은 세 가지 모두 충족 — 원인 일치, 올바른 복구(또는 수정하지 말아야 할 때 미수정), 다른 줄 미변경
- **Hypotheses**: 실험 전에 가설 기록. 결과 확인 후 프롬프트, 지표, 가설을 수정하지 않음
- **Procedure**: 개발 자료로 1차 실험 후 예시 1개 추가, CoT-SC 반복 수를 21회로 변경. 그 뒤 전체 자료에 1회만 실행 (7.1 참고)

## 5. Results

**Table 1.** baseline별 성공 수 (시험 284문제, gemma4:31b). 주 결과.

| baseline | 전체 (284) | 라벨 누락 (86) | 가짜 가지 (88) | 세그멘테이션 누락 (88) | 대조 (22) | 잘못된 복구 |
|---|---|---|---|---|---|---|
| **ReAct** | **192** (68%) | 58 | 40 | **72** | 22 | 55 |
| **Act-only** | **192** (68%) | **63** | 38 | 69 | 22 | 50 |
| CoT-SC | 183 (64%) | 59 | **42** | 60 | 22 | 48 |
| CoT | 171 (60%) | 60 | 30 | 59 | 22 | **46** |

**Table 2.** 같은 문제에서 한쪽만 성공한 수 (시험 284문제, McNemar 검정).

| 비교 (A 대 B) | A만 성공 | B만 성공 | p |
|---|---|---|---|
| ReAct 대 Act-only | 14 | 14 | 1.00 |
| ReAct 대 CoT | 42 | 21 | 0.01 |
| Act-only 대 CoT | 47 | 26 | 0.02 |
| CoT-SC 대 CoT | 24 | 12 | 0.07 |
| ReAct 대 CoT-SC | 32 | 23 | 0.28 |

**Table 3.** baseline별 비용 (시험 284문제).

| baseline | 문제당 시간 | 문제당 토큰 수 |
|---|---|---|
| ReAct | 48초 | 5.2만 |
| Act-only | 24초 | 3.9만 |
| CoT | 25초 | 1.4만 |
| CoT-SC | 355초 (일부 구간 GPU 공유로 실제보다 김) | 28.1만 |

**Table 4.** 사전 가설과 결과 (시험 284문제).

| 가설 | 결과 |
|---|---|
| ReAct > Act-only | **불일치** (192 대 192) |
| 복구가 필요한 문제에서 ReAct ≥ CoT | 일치 (98 대 90, 174문제 중) |
| 세그멘테이션 누락 문제에서 CoT ≥ ReAct | **불일치** (59 대 72) |
| CoT-SC ≥ CoT | 일치 (183 대 171) |
| 예시 추가 후 가짜 가지 성공률이 네 baseline 모두 상승 | **불일치** (7.1 참고) |

**Table 5.** 개발 62문제 결과 (참고). 프롬프트와 예시를 만들 때 참고한 자료라 주 결과로 쓰지 않음.

| baseline | 전체 (62) | 라벨 누락 (19) | 가짜 가지 (19) | 세그멘테이션 누락 (19) | 대조 (5) |
|---|---|---|---|---|---|
| ReAct | 55 | 19 | 14 | 17 | 5 |
| Act-only | 51 | 18 | 11 | 17 | 5 |
| CoT-SC | 57 | 17 | 16 | 19 | 5 |
| CoT | 52 | 17 | 11 | 19 | 5 |

- 도구를 쓰는 ReAct·Act-only가 가장 높고, 둘은 동률
- 도구 없는 CoT가 가장 낮음. CoT-SC는 그 사이
- 형식 오류로 끝난 문제 없음. 20단계 한도로 끝난 문제는 ReAct 3개, Act-only 2개

## 6. Findings

**1. acting(도구 사용)의 효과는 뚜렷 (ReAct·Act-only 대 CoT)**
- 도구를 쓰는 두 baseline 모두 CoT보다 21문제 높음 (p ≈ 0.01~0.02)
- 차이가 가장 큰 곳은 세그멘테이션 누락: ReAct 72, Act-only 69, CoT 59. 이 결함은 CT 영상을 확인해야 구분 가능
- CoT는 가짜 가지 문제 27개를 "세그멘테이션 누락"으로 답변. 도구를 쓰는 baseline은 3개뿐

**2. reasoning을 추가한 효과는 확인되지 않음 (ReAct 대 Act-only)**
- 전체 성공 수 동일 (192 대 192). 한쪽만 성공한 문제도 14 대 14
- 종류별로는 엇갈림: 가짜 가지와 세그멘테이션 누락은 ReAct가 2~3문제 높고, 라벨 누락은 Act-only가 5문제 높음
- ReAct는 "원래 없는 가지"라는 답이 22개로 Act-only(11개)의 두 배. 이 답이 정답인 문제는 없음

**3. 다수결은 CoT를 개선 (CoT-SC 대 CoT)**
- 12문제 상승 (183 대 171, p ≈ 0.07). 상승은 가짜 가지에서 발생 (42 대 30). 다른 종류는 1문제 이내 차이
- 토큰은 약 20배 사용. 토큰 5분의 1 수준인 ReAct보다 9문제 낮음 (p ≈ 0.28)

**4. 가짜 가지가 가장 어려움**
- 네 baseline 모두 성공률 34~48%
- 가장 흔한 실패는 원인을 "라벨 누락"으로 답하는 것 (21~38문제). 복구는 맞아도 원인이 틀림

### 6.1 Case Study

세 baseline이 같은 사실을 관찰한 가짜 가지 문제: "갈라지는 지점에 약 2 mm 길이의 매우 짧은 잔가지 2개 존재"

| baseline | 행동 | 결과 |
|---|---|---|
| ReAct | "실제 가지가 시작하는 곳에 짧은 잔가지가 있음. 가짜 가지"로 기록 | 성공 |
| Act-only | 같은 도구를 같은 순서로 사용, 같은 복구 수행. 원인은 "라벨 누락"으로 답변 | 실패 |
| CoT | 추론에 잔가지 2개와 길이를 적고도 "가짜 잔가지 없음"으로 결론 | 실패 |

이 문제는 "ReAct만 성공"한 14문제 중 번호가 가장 앞선 것. 반대로 "Act-only만 성공"한 문제도 14개이므로, 이 사례 하나로 ReAct가 우수하다고 볼 수 없음

### 6.2 Error Analysis

실패한 문제를 모델이 낸 답 기준으로 분류 (시험 284문제). 풀이를 사람이 읽고 분류한 것이 아니라 채점 결과로 기계적으로 나눈 것

| 실패 유형 | ReAct (92) | Act-only (92) | CoT (113) | CoT-SC (101) |
|---|---|---|---|---|
| 가짜 가지를 "라벨 누락"으로 답 | 32 | 38 | 28 | 21 |
| 가짜 가지를 "세그멘테이션 누락"으로 답 | 3 | 3 | 27 | 25 |
| 세그멘테이션 누락을 다른 원인으로 보고 수정 | 10 | 15 | 26 | 26 |
| "원래 없는 가지"로 답 | 22 | 11 | 6 | 2 |
| 라벨 누락을 다른 원인으로 답 | 5 | 6 | 14 | 14 |
| 원인은 맞으나 복구가 틀림 | 17 | 17 | 12 | 13 |
| 단계 한도 안에 미종료 | 3 | 2 | 0 | 0 |

### 6.3 Post-hoc Analysis: ReAct vs. Act-only

총점은 같지만 맞힌 문제는 다름. 한쪽만 성공한 28문제의 풀이를 읽고 분류. 실험 전에 계획한 분석이 아니라 결과를 본 뒤 추가한 사후 분석

**ReAct만 성공 (14문제): 근거를 해석해 결론을 내리는 단계에서 유리**

| 유형 | 문제 수 | 내용 |
|---|---|---|
| 같은 관찰, 같은 복구, 원인만 맞힘 | 7 | 두 baseline이 같은 도구를 같은 순서로 사용. Act-only는 짧은 잔가지를 보고도 "라벨 누락"으로 답변 |
| 수정하지 않고 사람에게 넘김 | 5 | 세그멘테이션 누락 문제. ReAct는 "이 지점에 이름 없는 가지가 없음 → CT 확인"으로 진행. Act-only는 다른 가지에 라벨을 붙이거나 다른 원인으로 답변 |
| 복구를 끝까지 수행 | 2 | Act-only는 원인을 맞히고도 수정 없이 종료 |

**Act-only만 성공 (14문제): 복구할 가지를 고르는 단계에서 유리**

| 유형 | 문제 수 | 내용 |
|---|---|---|
| ReAct가 다른 가지를 선택 | 10 | ReAct는 가지 조회를 더 여러 번 하고, "이 가지는 보통 더 길다" 같은 해부학 지식으로 추론해 다른 지점의 가지를 선택. 이 중 8문제는 원인은 맞음 |
| 세그멘테이션 누락을 복구 | 2 | 수정하면 안 되는 문제에서 ReAct가 라벨을 붙임 |
| 원인만 틀림 | 1 | 같은 복구, 원인을 "라벨 누락"으로 답변 |
| 과도한 탐색 후 "원래 없는 가지"로 답 | 1 | 17단계 탐색 후 수정 없이 종료 |

- reasoning은 **관찰한 근거에 이름을 붙이는 일**에는 도움이 되고, **어느 가지를 고칠지 정하는 일**에는 방해가 됨. 두 효과가 상쇄되어 총점이 같아짐
- Act-only는 예시의 순서를 그대로 따라 첫 후보를 선택. ReAct는 추론하며 후보를 넓히다가 틀린 가지에 도달
- 28문제를 한 사람이 읽고 나눈 분류이며, 유형별 문제 수가 적어 경향으로만 해석

## 7. Discussion

논문의 주장과 비교

| 논문의 주장 | 이 프로젝트 |
|---|---|
| reasoning과 acting을 함께 하면 acting만 할 때보다 우수 | 불일치. 동률 (192 대 192) |
| 도구로 확인하면 추론만 할 때보다 사실에 근거한 답 | 일치. 도구를 쓰는 baseline이 CoT보다 21문제 높음 |
| CoT-SC가 CoT보다 우수 | 일치 (183 대 171) |
| 작은 모델에서는 ReAct가 가장 낮음 | 불일치. ReAct는 공동 1위 |

- 이 과제에서 성능을 가른 것은 reasoning 기록 여부가 아니라 도구로 영상과 구조를 직접 확인할 수 있는지였음
- reasoning 효과가 나타나지 않은 이유로 가능한 설명: 도구 9개의 사용 순서가 예시로 거의 정해져 있어, 생각을 적지 않아도 같은 순서로 확인하게 됨. 이 설명은 검증하지 않음

### 7.1 Development vs. Test

- 개발 63문제로 한 1차 실험(예시 2개, CoT-SC 10회)에서는 ReAct 54, Act-only 48, CoT 48, CoT-SC 45로 ReAct가 6문제 높았음 (p ≈ 0.18)
- 1차 결과를 보고 가짜 가지 예시 1개를 추가하고 CoT-SC를 21회로 변경. 이후 전체 자료에 1회 실행
- 시험 284문제에서는 ReAct와 Act-only의 차이가 재현되지 않음. 적은 문제 수에서 본 차이는 우연일 수 있음을 보여 주는 결과
- 가짜 가지 성공률: 1차 개발 자료에서 ReAct 70%, Act-only 35%, CoT 35%, CoT-SC 25% → 시험 자료에서 45%, 43%, 34%, 48%. 자료가 달라 직접 비교는 불가

## 8. Limitations

- **reasoning 효과 없음은 이 설정에 한정**: 모델 1개, 예시 3개, 도구 9개 설정의 결과
- **시험 자료의 사용 이력**: 시험 284문제는 다른 프롬프트를 평가하는 데 한 번 사용된 자료. 이 프로젝트의 네 baseline은 시험 자료를 보고 수정한 적 없음
- **주입한 결함**: 실제 임상 오류가 아님. "원래 그 가지가 없는 사람" 문제가 없어, 영상을 보지 못하는 CoT도 세그멘테이션 누락을 추측으로 맞힐 수 있음
- **Error Analysis는 기계적 분류**: 풀이를 사람이 읽고 원인을 판정한 것이 아님
- **CoT-SC 시간**: 일부 구간에서 GPU를 다른 작업과 함께 사용해 실제보다 길게 측정
- **논문에 있으나 수행하지 않은 것**: Standard 프롬프트 baseline, ReAct와 CoT-SC를 결합한 baseline

## 9. Repository

```
README.md          이 문서
figures/           그림 (결과, 실험 설계)
prompts/           프롬프트 (공통 1개 + 블록 3개)
tools/env.py       도구 9개
tools/imaging.py   영상 확인 함수
run.py             네 baseline 실행 코드
requirements.txt   필요한 파이썬 패키지
LICENSE            MIT 라이선스
```

- **미포함**: 문제 파일, 문제 생성 코드, 사례 파일 입출력 코드, 채점 코드, CT 영상
- 이 저장소만으로는 실행 불가. 프롬프트, 도구, 실행 방식 공개가 목적
- 프롬프트와 코드는 실험에 쓴 것과 동일. 단, 공개할 수 없는 내부 도구 이름 1개를 일반 표현으로 교체, 미공개 코드를 불러오는 부분은 정리

## License

- 이 저장소의 프롬프트와 코드: [MIT License](LICENSE)
- CT 데이터(AeroPath)와 AirMorph는 이 저장소에 포함되지 않으며, 각 원 저장소의 라이선스를 따름

## References

1. Yao 외, [*ReAct: Synergizing Reasoning and Acting in Language Models*](https://arxiv.org/abs/2210.03629), ICLR 2023
2. Zhang 외, [*Multi-site, Multi-domain Airway Tree Modeling (ATM'22): A Public Benchmark for Pulmonary Airway Segmentation*](https://arxiv.org/abs/2303.05745), 2023
3. Støverud 외, [*AeroPath: An airway segmentation benchmark dataset with challenging pathology*](https://arxiv.org/abs/2311.01138), 2023. 데이터: [GitHub](https://github.com/raidionics/AeroPath), [Hugging Face](https://huggingface.co/datasets/andreped/AeroPath)
4. [AirMorph](https://github.com/EndoluminalSurgicalVision-IMR/AirMorph): 기도 세그멘테이션과 해부학적 라벨링 도구
