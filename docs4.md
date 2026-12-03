Task 4. OES Backend Operations Handbook 작성

1. 목적

기존에 수행한 OES 시스템 분석 결과와 사용자가 확인한 운영 정보를 기반으로 실제 운영에 사용할 수 있는 OES Backend Operations Handbook을 작성한다.

문서의 독자는 다음과 같다.

- OES Backend 운영 담당자
- OES Backend 개발자
- 시스템 운영을 이해해야 하는 고객사 담당자
- 신규 인수인계 담당자

기술적인 정확성을 유지하면서도 처음 접하는 사람이 시스템 구조와 운영 방법을 이해할 수 있도록 작성한다.

2. 작성 기준

다음 자료를 우선순위에 따라 활용한다.

1. 실제 소스 코드
2. 설정 파일 및 배포 설정
3. Airflow DAG
4. Jenkins Pipeline
5. 실제 DB 및 Iceberg 메타데이터
6. 사용자가 제공한 운영 정보
7. 이전 분석 보고서

서로 다른 자료의 내용이 충돌하면 임의로 하나를 선택하지 말고 충돌 내용을 표시한다.

미확인 정보는 미확인 상태로 남긴다.

실제 구현된 기능과 향후 개선 계획을 구분한다.

3. 전체 문서 구성

다음 8개 챕터를 작성한다.

01. Overview

포함 내용:

- OES의 목적
- 시스템 역할
- 운영 범위
- Backend 기술 스택
- 외부 시스템 연계
- 데이터 처리 규모
- 주요 구성요소
- 운영자가 알아야 할 핵심 사항

시스템 개요는 간결하게 작성한다.

02. Architecture

가장 중요한 챕터 중 하나다.

다음 구조를 Mermaid로 표현한다.

전체 아키텍처

- EDS
- FDS API
- MinIO
- E-Hub Kafka
- oes_data_stream
- Wafer Information Provider
- oes_wafer_stream
- Apache Iceberg
- Oracle
- Airflow
- Kubernetes

Pipeline A: oes_data_stream

Kafka 메타데이터 수신부터 FDS API 다운로드, 파싱, Wafer 정보 Join, Iceberg 적재까지 전체 흐름을 표현한다.

Pipeline B: oes_wafer_stream

Kafka JSON 메시지 수신부터 Iceberg 적재까지 표현한다.

Wafer Data Enrichment

oes_wafer_stream의 데이터와 파싱된 DataFrame이 어떤 방식으로 Join되는지 설명한다.

Wafer 정보가 없는 경우 현재 시간을 사용하는 처리도 별도로 표현한다.

Application Recovery Architecture

Airflow가 Spark Application CR을 조회하고 필요시 Application을 제출하는 흐름을 표현한다.

Deployment Architecture

Jenkins CI, Git Commit/Push, Airflow Git Sync, Application 재기동 흐름을 표현한다.

각 다이어그램 아래에는 핵심 내용만 간결하게 설명한다.

03. Deployment

실제 배포 절차를 작성한다.

포함 내용:

- Jenkins CI Pipeline
- Docker Image Build
- Image Tag 관리
- Airflow Git Sync 대상 저장소
- Git Commit / Push
- 기존 Application 중지
- Airflow Recovery DAG를 통한 신규 Application 제출
- 배포 결과 확인
- 롤백 방법
- 배포 실패 시 확인 사항

UI 조작은 실제 화면 캡처나 단계별 번호로 표현한다.

Git 작업은 실제 저장소 구조와 브랜치 전략에 맞는 명령어를 제공한다.

확인되지 않은 명령어를 임의로 만들지 않는다.

04. Data Management

다음 항목을 작성한다.

Kafka

- Topic
- Consumer Group
- 메시지 Schema
- Offset
- Consumer Lag
- Checkpoint

FDS / MinIO

- 원본 파일 다운로드 구조
- FDS API 연계
- Bucket 및 주요 경로
- Token 저장 경로
- Checkpoint 저장 경로

Iceberg

- oes_data_stream
- oes_wafer_stream
- 테이블 Schema
- 주요 컬럼
- Partition
- 데이터 적재 방식
- Snapshot 및 Manifest 개념

Oracle

- 파싱 디버깅용 테이블
- 파일 식별 Key
- 실패 정보
- 실패 사유
- 데이터 추적 SQL
- Iceberg 데이터와 비교하는 방법

Oracle의 파일 Key를 중심으로 다음 세 가지를 추적하는 방법을 반드시 작성한다.

1. Oracle 디버깅 테이블
2. OpenSearch 로그
3. oes_data_stream Iceberg 테이블

실제 Key 컬럼명을 코드에서 확인한다.

05. Monitoring & Daily Operations

가장 실무적인 챕터로 작성한다.

Grafana Dashboard

다음 Panel을 설명한다.

- oes_data_stream Application 상태
- oes_wafer_stream Application 상태
- Consumer Lag
- Parsing Failure Count
- Average File Size
- Batch Duration
- Batch File Count
- Skip Count
- Download Count
- Parsing Count
- Iceberg Row Count

각 Panel에 대해 목적, Metric, 정상 기준, 이상 징후, 후속 확인 방법을 설명한다.

Infrastructure Monitoring Dashboard는 별도 섹션으로 다룬다.

OpenSearch 로그는 현재 운영 방식과 Grafana 통합 개선 계획을 구분한다.

Spark UI

- Application 상태
- Streaming Query
- Batch 처리시간
- Job / Stage
- Executor
- 실패 및 재시도
- 병목 확인 방법

실제 확인 가능한 항목을 기준으로 작성한다.

일상 점검 절차

다음 순서로 표현한다.

1. Grafana Dashboard 확인
2. 두 Streaming Application 상태 확인
3. Consumer Lag 확인
4. Batch 처리시간 및 파일 처리량 확인
5. 실패 파일 발생 여부 확인
6. Oracle 디버깅 테이블 조회
7. 파일 Key 확보
8. OpenSearch 로그 추적
9. Iceberg 적재 결과 확인
10. Recovery Batch 실행 결과 확인

Recovery Batch

20분 주기로 실행되는 재처리 구조를 설명한다.

- 재처리 대상 선정 기준
- 재처리 수행 방식
- 성공 여부 확인
- 반복 실패 시 대응
- 데이터 중복 및 정합성 확인

Application Recovery

Recovery Batch와 구분해서 설명한다.

- Spark CR 조회
- Application 상태 판단
- Spark Application 제출
- 재기동 결과 확인
- 복구 실패 시 확인 방법

06. Troubleshooting

실제 발생 사례를 중심으로 작성한다.

각 사례는 다음 구조를 사용한다.

- 증상
- 영향
- 확인 방법
- 로그 확인
- 원인
- 해결 방법
- 정상화 검증

실제 확인된 장애 사례와 일반적인 장애 대응 가이드를 구분한다.

발생 이력이 없는 문제를 실제 장애 사례로 작성하지 않는다.

07. Maintenance

Airflow에서 실행하는 네 가지 Iceberg Maintenance를 각각 설명한다.

1. Expire Snapshots
2. Remove Orphan Files
3. Rewrite Data Files
4. Rewrite Manifests

각 작업에 대해 다음 내용을 작성한다.

- 목적
- 실행 주기
- 대상 테이블
- 내부 동작
- 주요 설정
- 실행 결과 확인
- 성능 및 리소스 영향
- 실패 시 대응
- 주의사항

실제 실행 주기는 다음을 기본 정보로 사용하되 DAG에서 검증한다.

대상| 실행 주기
oes_data_stream| 매일 00:30
oes_wafer_stream| 매일 03:00, 15:00

08. Appendix

다음 정보를 수록한다.

- 주요 SQL
- Git 명령어
- Kubernetes 명령어
- Spark 관련 명령어
- Airflow 관련 정보
- MinIO 주요 경로
- 주요 테이블 정의
- 환경 설정 목록
- 용어 사전
- 변경 이력

4. Improvement History

Troubleshooting과 별도로 실제 개선 이력을 작성한다.

사례 1. Greedy Partitioning

- 기존 파일 크기 편차 문제
- Executor 작업 불균형
- 기존 처리시간 2~15분
- Greedy Partitioning 적용
- 개선 후 2분 이내 처리
- 구현 방식
- 성능 개선 효과

사례 2. Iceberg Maintenance / MinIO 요청 부하

- Snapshot Expiration 관련 Object 요청 증가
- Remove Orphan Files의 ListObjects 부하
- 과거 초당 약 500~700건의 요청이 발생한 사례
- 실제 발생 원인 및 개선 이력

두 사례 모두 실제 코드와 운영 기록에서 확인되는 내용으로 상세화한다.

5. 이미지 및 GIF 삽입

사용자가 제공한 SCREENSHOT_CHECKLIST.md를 참고한다.

이미지가 필요한 곳에 다음 형식으로 삽입 위치를 표시한다.

<!-- SCREENSHOT REQUIRED
File: images/dashboard/oes-overview.png
Purpose: 두 Streaming Application 상태 및 주요 Metric 확인
-->

사용자가 제공하지 않은 이미지 파일을 생성하거나 존재한다고 가정하지 않는다.

GIF는 사용자가 제공한 경우에만 참조한다.

Mermaid로 표현할 수 있는 흐름은 불필요하게 GIF로 만들지 않는다.

6. 문서 품질 기준

- 본문은 간결하게 작성한다.
- 시각 자료를 적극 활용한다.
- 아키텍처는 Mermaid로 작성한다.
- 복잡한 절차는 Flowchart로 표현한다.
- 긴 설명보다 표와 리스트를 우선한다.
- 각 챕터에서 관련 챕터로 이동하는 내부 링크를 제공한다.
- 실제 운영 명령어는 실행 조건과 위험성을 설명한다.
- 데이터 유실 가능성이 있는 작업은 명확히 경고한다.
- 고객사 담당자도 이해할 수 있도록 약어와 기술 용어를 설명한다.

7. 산출물

Task 3에서 정의한 디자인 시스템과 디렉터리 구조를 그대로 사용하여 다음을 작성한다.

- README.md
- 01-overview.md
- 02-architecture.md
- 03-deployment.md
- 04-data-management.md
- 05-monitoring-operations.md
- 06-troubleshooting.md
- 07-maintenance.md
- 08-appendix.md
- CHANGELOG.md
- Improvement History 문서

모든 문서는 Markdown으로 작성한다.

마지막으로 아직 사용자 확인이 필요한 부분을 별도의 미완성 항목 목록으로 작성한다.
