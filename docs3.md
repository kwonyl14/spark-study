Task 3. Standard Markdown Design System 및 Documentation Template 생성

1. 목적

OES Operations Handbook과 향후 사내 다른 시스템의 운영 매뉴얼에서 공통으로 사용할 Markdown 디자인 시스템을 정의한다.

문서는 일반적인 Markdown 렌더러에서 읽기 쉬워야 하며, 현재 사내 문서 시스템에서 지원하는 Mermaid와 GIF 기능을 활용한다.

2. 디자인 방향

다음 디자인 원칙을 적용한다.

- Modern Engineering Documentation 스타일
- 불필요한 장식 최소화
- 정보 밀도가 높은 기술 문서
- 짧은 설명과 시각 자료 중심
- 일관된 제목 및 목차 체계
- 중요한 운영 정보를 쉽게 구분
- 긴 문단 대신 표, 리스트, 다이어그램 활용
- 모든 문서는 Markdown으로 작성

PPT처럼 장식적인 레이아웃을 구현하지 않는다.

기술 문서로서 전문성과 가독성을 우선한다.

3. 공통 문서 구조

모든 시스템은 다음 기본 목차를 사용한다.

1. Overview
2. Architecture
3. Deployment
4. Data Management
5. Monitoring & Operations
6. Troubleshooting
7. Maintenance
8. Appendix

시스템에 해당 기능이 없는 경우 임의로 내용을 생성하지 않는다.

필요한 경우 해당 챕터를 N/A로 표시하거나 시스템 특화 챕터를 추가한다.

4. Markdown 작성 규칙

4.1 Heading

- 문서 제목은 H1
- 대분류는 H2
- 하위 항목은 H3
- 세부 항목은 H4
- 지나치게 깊은 제목 계층은 사용하지 않는다.

4.2 Table

다음 정보에 표를 우선 활용한다.

- 시스템 구성요소
- 환경 설정
- Kafka Topic
- 데이터베이스 테이블
- 주요 컬럼
- Dashboard Metric
- 운영 점검 항목
- 장애 유형
- 변경 이력

표의 셀에는 긴 문장을 넣지 않는다.

4.3 Callout

표준 Markdown 인용문을 사용하여 다음 네 가지 유형을 구분한다.

«[!NOTE]
일반적인 참고사항»

«[!TIP]
운영 효율을 높이는 팁»

«[!WARNING]
작업 전 확인해야 할 주의사항»

«[!CAUTION]
서비스 장애, 데이터 유실 또는 중복 적재 위험이 있는 작업»

단, 실제 렌더러가 위 문법을 지원하지 않는 경우 일반 Markdown 인용문과 제목을 조합한 호환 방식으로 대체한다.

4.4 Mermaid

아키텍처와 처리 흐름은 가능한 한 Mermaid로 표현한다.

권장 다이어그램 유형:

- flowchart: 시스템 아키텍처 및 데이터 흐름
- sequenceDiagram: 시스템 간 API 및 메시지 통신
- stateDiagram-v2: Application 상태 및 복구
- flowchart: 운영자 점검 및 장애 대응 절차

Mermaid 다이어그램은 한 화면에서 전체 흐름을 이해할 수 있도록 구성한다.

너무 복잡한 경우 하위 프로세스를 분리한다.

4.5 GIF 및 이미지

GIF는 실제 운영 절차를 설명할 때만 사용한다.

예시:

- Grafana Dashboard 탐색
- Airflow DAG 실행 및 확인
- Jenkins 배포 과정
- Spark UI에서 처리 상태 확인

움직임이 필요하지 않은 아키텍처는 Mermaid로 표현한다.

이미지는 상대 경로를 사용한다.

예시:

"images/dashboard/oes-overview.png"

이미지 파일은 목적에 맞는 디렉터리에 분류한다.

4.6 코드 블록

명령어, SQL, 설정 파일, 로그 예시는 언어를 명시한다.

예시:

- bash
- sql
- yaml
- json
- java
- python

실제 운영 명령어에는 실행 전제조건과 예상 결과를 함께 설명한다.

실행하면 안 되는 예시 명령어는 실제 명령어와 명확히 구분한다.

5. 운영 절차 표준 포맷

운영 절차는 다음 구조를 사용한다.

1. 목적
2. 실행 조건
3. 사전 확인
4. 수행 절차
5. 정상 결과
6. 실패 시 대응
7. 주의사항

6. 장애 대응 표준 포맷

모든 장애 문서는 다음 구조를 사용한다.

1. 증상
2. 영향 범위
3. 확인 위치
4. 원인
5. 상세 확인 방법
6. 조치 방법
7. 정상화 검증
8. 관련 문서 링크

확인되지 않은 원인은 추측으로 확정하지 않는다.

7. Dashboard 설명 표준

각 Dashboard는 다음 구조로 설명한다.

- Dashboard 목적
- 접근 방법
- 주요 Panel
- Metric 설명
- 정상 기준
- 이상 징후
- 추가 확인 방법
- 관련 장애 대응 문서

Metric마다 실제 수집되는 값과 단위를 기준으로 작성한다.

정상 임계값을 확인할 수 없다면 임의의 숫자를 작성하지 않는다.

8. 공통 문서 메타데이터

각 문서의 상단에 다음 정보를 제공한다.

- 시스템명
- 문서명
- 문서 버전
- 최종 수정일
- 담당 조직
- 문서 상태
- 관련 시스템

9. 표준 디렉터리 구조

다음 구조를 기본으로 한다.

operations-handbook/
├── README.md
├── 01-overview.md
├── 02-architecture.md
├── 03-deployment.md
├── 04-data-management.md
├── 05-monitoring-operations.md
├── 06-troubleshooting.md
├── 07-maintenance.md
├── 08-appendix.md
├── images/
│   ├── architecture/
│   ├── dashboard/
│   ├── deployment/
│   └── operation/
├── templates/
│   ├── operation-template.md
│   ├── troubleshooting-template.md
│   └── dashboard-template.md
└── CHANGELOG.md

10. 산출물

다음 파일을 작성한다.

1. "DOCUMENTATION_DESIGN_GUIDE.md"
2. "DOCUMENTATION_TEMPLATE.md"
3. "templates/operation-template.md"
4. "templates/troubleshooting-template.md"
5. "templates/dashboard-template.md"

다른 시스템에서도 그대로 사용할 수 있도록 OES에 종속된 명칭과 값을 공통 템플릿에 하드코딩하지 않는다.

최종 산출물은 Markdown 렌더링 호환성을 우선한다.
