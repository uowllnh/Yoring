# Yoring

> 사용자의 데이터 소비 패턴과 이용 조건을 바탕으로 통신사 요금제를 비교하고 추천하는 Android 앱입니다.

<br />

<p align="center">
  <img src="https://raw.githubusercontent.com/uowllnh/portfolio/main/src/assets/image/yoring_Cover.png" width="800" alt="Yoring 프로젝트 화면" />
</p>

<br />

## 🔗 배포 및 관련 링크

- **GitHub:** [저장소 바로가기](https://github.com/uowllnh/Yoring)

<br />

## 📌 프로젝트 소개

통신사별 요금제는 종류와 혜택 구조가 달라 사용자가 자신의 이용 패턴에 맞는 상품을 직접 비교하기 어렵습니다. 기존 통신사 앱은 자사 요금제를 중심으로 제공하기 때문에 여러 통신사를 한눈에 살펴보기도 쉽지 않았습니다.

Yoring은 **데이터 사용량, 통화·문자 사용량, 연령대, 이용 목적에 맞는 요금제를 찾는 사용자**를 위해 제작했습니다. 단계별 질문으로 조건을 수집하고, 결과 화면에서 요금제의 가격과 혜택을 비교할 수 있도록 모바일 정보 구조를 설계했습니다.

<br />

## 📅 개발 기간

- 2023.11 ~ 2024.11

<br />

## 👥 개발 인원 및 역할

### 팀 프로젝트

| 구분 | 역할 | 담당 업무 |
| --- | --- | --- |
| 본인 | Front-End | UI/UX 기획, Android XML 화면 구현, 사용자 흐름 설계, 추천 결과 UI |
| 팀원 1 | Back-End | API 및 추천 데이터 처리 |
| 팀원 2 | Back-End | 서버·데이터 구조 설계 |

<br />

## 🛠 기술 스택

### Android

<p>
  <img src="https://img.shields.io/badge/Java-007396?style=flat-square&logo=openjdk&logoColor=white" alt="Java" />
  <img src="https://img.shields.io/badge/Android_Studio-3DDC84?style=flat-square&logo=androidstudio&logoColor=white" alt="Android Studio" />
  <img src="https://img.shields.io/badge/Android_XML-3DDC84?style=flat-square&logo=android&logoColor=white" alt="Android XML" />
</p>

### Data / Collaboration

<p>
  <img src="https://img.shields.io/badge/Firebase-DD2C00?style=flat-square&logo=firebase&logoColor=white" alt="Firebase" />
  <img src="https://img.shields.io/badge/Figma-F24E1E?style=flat-square&logo=figma&logoColor=white" alt="Figma" />
  <img src="https://img.shields.io/badge/GitHub-181717?style=flat-square&logo=github&logoColor=white" alt="GitHub" />
</p>

<br />

## ✨ 주요 기능

### 1. 사용자 조건 기반 요금제 추천

<p align="center">
  <img src="https://raw.githubusercontent.com/uowllnh/portfolio/main/src/assets/image/yoring3.png" width="700" alt="Yoring 요금제 추천 입력 화면" />
</p>

- 원하는 데이터 용량과 월 이용 금액을 입력할 수 있습니다.
- 실제 데이터, 통화, 문자 사용량과 부가 조건을 단계별로 선택합니다.
- 현재 진행 단계를 시각적으로 표시해 긴 설문 흐름의 이탈을 줄였습니다.

### 2. 추천 결과와 요금제 비교

<p align="center">
  <img src="https://raw.githubusercontent.com/uowllnh/portfolio/main/src/assets/image/yoring4.png" width="700" alt="Yoring 요금제 추천 결과 화면" />
</p>

- 입력 조건에 맞는 요금제 정보를 카드 형태로 제공합니다.
- 요금제명, 월 가격, 데이터, 주요 혜택을 구분해 보여줍니다.
- 여러 통신사의 상품을 같은 정보 구조에서 비교할 수 있습니다.

### 3. 스마트폰 정보와 찜 목록

<p align="center">
  <img src="https://raw.githubusercontent.com/uowllnh/portfolio/main/src/assets/image/yoring7.png" width="700" alt="Yoring 찜 목록 화면" />
</p>

- 제조사와 기기별 스마트폰 정보를 탐색할 수 있습니다.
- 상세 화면에서 기기의 주요 정보를 확인합니다.
- 관심 요금제를 찜 목록에 모아 다시 비교할 수 있습니다.

<br />

## 🖥 화면 구성

| 화면 | 설명 |
| --- | --- |
| 메인 화면 | 요금제 추천, 비교, 기기 정보의 진입점을 제공합니다. |
| 간편 추천 | 핵심 조건을 빠르게 선택해 추천 결과를 확인합니다. |
| 상세 추천 | 데이터·통화·문자와 부가 조건을 단계별로 입력합니다. |
| 추천 결과 | 조건에 맞는 요금제와 주요 혜택을 카드로 제공합니다. |
| 스마트폰 목록 | 제조사와 모델별 기기를 탐색합니다. |
| 스마트폰 상세 | 선택한 기기의 상세 정보를 확인합니다. |
| 찜 목록 | 저장한 요금제를 한곳에서 비교합니다. |

<br />

## 📁 폴더 구조

```text
app
├── build
│   ├── intermediates
│   └── outputs
│       └── apk
└── src
    └── main
```

> 현재 공개 저장소에는 빌드 산출물 위주로 등록되어 있으며 Java 소스, XML 레이아웃, Gradle 설정 파일은 포함되어 있지 않습니다. 위 구조는 공개 저장소의 현재 상태를 기준으로 작성했습니다.

<br />

## 🔍 주요 구현 내용

### 단계형 추천 흐름

한 화면에 모든 질문을 노출하지 않고 데이터량, 예산, 통화·문자, 부가 조건을 단계별 화면으로 분리했습니다. 현재 단계를 표시하고 이전 선택을 유지해 사용자가 추천 결과까지 자연스럽게 이동할 수 있도록 구성했습니다.

### 정보 우선순위 기반 카드 UI

추천 결과의 요금제명, 가격, 데이터, 혜택을 시각적으로 분리했습니다. 반복되는 결과 형식을 카드 패턴으로 통일해 통신사가 달라도 같은 기준으로 비교할 수 있도록 했습니다.

### 협업을 위한 데이터 구조 정의

백엔드 담당자와 사용자 입력값과 추천 결과의 데이터 형식을 먼저 협의했습니다. 화면에서 필요한 필드와 예외 상황을 공유해 API 응답이 UI 구조와 자연스럽게 연결되도록 했습니다.

<br />

## 🚨 문제 해결 경험

### 문제 1. 긴 설문 흐름의 사용자 이탈

**문제**

추천 조건이 많아질수록 사용자가 현재 위치와 남은 단계를 알기 어려웠습니다.

**원인**

모든 입력을 한 번에 요구하면 화면 정보량이 늘고 작업의 끝을 예측하기 어렵습니다.

**해결**

질문을 목적별 단계로 나누고 진행 상태 UI를 추가했습니다. 한 단계에서는 필요한 선택지만 보여주도록 정보량을 줄였습니다.

**결과**

사용자가 현재 진행 상황을 쉽게 파악하고 추천 결과까지 자연스럽게 이동할 수 있게 됐습니다.

---

### 문제 2. 추천 결과의 낮은 가독성

**문제**

요금제 정보와 혜택을 한 영역에 나열하면 핵심 조건을 빠르게 비교하기 어려웠습니다.

**원인**

가격, 데이터, 부가 혜택의 시각적 우선순위가 구분되지 않았습니다.

**해결**

요금제명과 가격을 강조하고 데이터와 혜택을 별도 영역으로 분리한 카드 UI를 적용했습니다.

**결과**

사용자가 여러 추천 결과의 핵심 차이를 더 빠르게 확인할 수 있게 됐습니다.

<br />

## 💡 프로젝트를 통해 배운 점

- 사용자의 실제 문제를 먼저 정의한 뒤 화면 구조를 설계하는 과정의 중요성을 배웠습니다.
- 모바일 UI에서는 정보 우선순위와 시각적 위계가 탐색 효율에 큰 영향을 준다는 점을 경험했습니다.
- 백엔드와 데이터 구조를 먼저 협의하면 화면 구현과 API 연동 과정이 수월해진다는 점을 배웠습니다.
- 프론트엔드 개발자는 UI뿐 아니라 데이터가 화면에 연결되는 방식까지 이해해야 함을 확인했습니다.

<br />

## 🔧 개선 예정 사항

- [ ] 최신 요금제 데이터 API 연동
- [ ] 추천 기준과 결과에 대한 설명 기능
- [ ] 찜 목록 영구 저장 및 사용자 계정 연동
- [ ] 다양한 Android 화면 크기 대응 강화
- [ ] 추천 로직과 주요 화면 테스트 작성

<br />

## 🚀 실행 방법

현재 공개 저장소에는 Android Studio에서 프로젝트를 다시 빌드하는 데 필요한 소스와 Gradle 설정이 없어 직접 실행할 수 없습니다.

실행 가능한 형태로 공개하려면 다음 파일을 복원해야 합니다.

- 프로젝트 및 앱 모듈의 Gradle 설정
- `app/src/main/java`의 Java 소스
- `app/src/main/res`의 XML 레이아웃과 리소스
- `AndroidManifest.xml`
- Firebase 연동 시 필요한 로컬 설정

> Firebase 설정 파일과 실제 키 등 비밀 정보는 공개 저장소에 업로드하지 않습니다.

### SKT 요금제 데이터 생성

T world의 요금제 목록을 현재 앱의 `SubscriptionPlan` 형식으로 변환하려면 프로젝트
루트에서 다음 명령을 실행합니다.

```bash
python3 tools/crawl_skt_plans.py
```

생성된 `firebase-skt-plans.json`은 Firebase 콘솔의 **Realtime Database → 데이터 →
JSON 가져오기**에서 데이터베이스 루트에 가져올 수 있습니다. 기존
`SubscriptionPlan`을 유지하며 합치려면 가져오기 전에 파일 내용을 확인하세요.

목록 API는 상품명에 포함된 경우를 제외하면 5G/LTE 구분을 제공하지 않습니다.
미확인 상품을 특정 망으로 저장해야 할 때만 다음 옵션을 사용합니다.

```bash
python3 tools/crawl_skt_plans.py --default-network 5G
```

KT 통합 요금제 목록도 같은 앱 데이터 형식으로 생성할 수 있습니다.

```bash
python3 tools/crawl_kt_plans.py
```

결과는 `firebase-kt-plans.json`에 생성됩니다. KT 응답은 JSON이 아닌 HTML이므로
대표 상품과 세부 요금제 표를 함께 분석하며, 페이지 번호는 빈 목록이 나올 때까지
자동으로 증가합니다.

LG U+ 전체 요금제는 다음 명령으로 생성합니다.

```bash
python3 tools/crawl_lgu_plans.py
```

결과는 `firebase-lgu-plans.json`에 생성됩니다.

SKT와 KT 결과를 Firebase에 한 번에 가져올 파일로 합치려면 다음을 실행합니다.

```bash
python3 tools/merge_plan_json.py \
  firebase-skt-plans.json firebase-kt-plans.json firebase-lgu-plans.json \
  -o firebase-all-plans.json
```
