Task 1. OES Backend 시스템 분석 및 운영 문서 작성 사전 조사

1. 목적

현재 저장소와 관련 설정 파일을 분석하여 OES Backend의 실제 시스템 구조와 운영 방식을 파악한다.

최종 목표는 운영자 및 백엔드 개발자가 사용할 수 있는 OES Operations Handbook을 Markdown으로 제작하는 것이다.

단, 이번 단계에서는 최종 매뉴얼을 작성하지 않는다.

먼저 소스 코드와 설정을 분석하여 시스템의 전체 구조, 데이터 흐름, 운영 방식, 장애 대응 방법을 파악하고 문서 작성에 필요한 사실 정보를 정리한다.

2. 분석 대상

저장소와 접근 가능한 관련 프로젝트를 확인하고 다음 항목을 조사한다.

2.1 Streaming Applications

OES에는 두 개의 Streaming Application이 존재한다.

Application A: oes_data_stream

- EDS 시스템이 제공하는 원본 파일 메타데이터를 Kafka에서 수신한다.
- EDS는 FDS API를 통해 원본 파일을 MinIO에 업로드한다.
- OES는 Kafka 메시지의 메타데이터를 이용해 FDS API를 호출하고 원본 파일을 다운로드한다.
- 다운로드한 파일을 파싱한다.
- 파싱 결과를 oes_wafer_stream의 데이터와 Join하여 wafer_datetime을 보완한다.
- 매칭되는 Wafer 정보가 없으면 현재 시간을 대체값으로 사용한다.
- 최종 데이터를 Apache Iceberg 테이블에 적재한다.
- 대상 테이블: oes_data_stream

Application B: oes_wafer_stream

- 별도의 Kafka Topic에서 Wafer Information JSON 메시지를 수신한다.
- 원본 파일 다운로드 없이 메시지를 처리한다.
- 수신한 정보를 Apache Iceberg 테이블에 적재한다.
- 대상 테이블: oes_wafer_stream
- 해당 Kafka 메시지의 최초 제공 시스템은 아직 확인되지 않았다.

위 내용은 조사 시작을 위한 알려진 정보다. 실제 구현과 다른 부분이 있다면 코드와 설정을 기준으로 차이를 명시한다.

2.2 외부 시스템 및 인프라

다음 시스템과의 연계 구조를 조사한다.

- EDS
- FDS API
- E-Hub Kafka
- MinIO
- Kubernetes
- Spark
- Apache Iceberg
- Airflow
- Jenkins
- Oracle
- OpenSearch
- Grafana
- Spark UI

각 시스템에 대해 다음 정보를 조사한다.

- 연계 목적
- 호출 또는 통신 방식
- 데이터 흐름
- 관련 코드 위치
- 설정 파일
- 운영상 의존성
- 장애 발생 시 영향

MinIO는 별도 운영 조직에서 관리한다. OES 관점에서는 필요한 Bucket과 경로 및 접근 용도만 조사한다. MinIO 인프라 자체의 운영 절차는 작성 대상에서 제외한다.

2.3 Airflow

다음 작업을 담당하는 DAG를 모두 찾아 분석한다.

1. oes_data_stream Maintenance
   
   - 매일 00:30 실행

2. oes_wafer_stream Maintenance
   
   - 매일 03:00, 15:00 실행

3. Recovery Batch
   
   - 20분 주기
   - 일시적인 처리 실패 데이터 재처리

4. Streaming Application Recovery
   
   - 주기적으로 Spark Application Custom Resource 상태 조회
   - 앱 상태 확인
   - 필요시 Spark Application 직접 제출

Maintenance에는 다음 네 가지 작업이 포함된다.

- Expire Snapshots
- Remove Orphan Files
- Rewrite Data Files
- Rewrite Manifests

각 DAG에 대해 실제 구현, 실행 순서, 조건, 실패 처리, 재시도, 영향 범위를 조사한다.

2.4 Jenkins 및 배포

실제 CI/CD 구성을 분석한다.

알려진 배포 흐름은 다음과 같다.

1. Jenkins에서 애플리케이션 이미지를 빌드한다.
2. 새로운 이미지 태그 정보를 Airflow Git Sync 대상 저장소에 반영한다.
3. Git Commit 및 Push를 수행한다.
4. 기존 Streaming Application을 중지한다.
5. Airflow의 주기적인 Application Recovery 작업이 중지 상태를 감지한다.
6. 새로운 이미지 태그를 기준으로 Spark Application을 제출한다.

실제 코드 및 배포 설정을 분석하여 위 흐름을 검증하고, 차이점이 있으면 수정한다.

3. 필수 분석 항목

3.1 데이터 처리 구조

- Kafka Topic 및 Consumer 설정
- 메시지 Schema 및 주요 필드
- Offset 및 Checkpoint 관리
- 파일 다운로드 과정
- FDS API 호출 과정
- 파일 파싱 구조
- Greedy Partitioning 구현
- DataFrame Join 조건
- wafer_datetime 생성 및 대체값 처리
- Iceberg Write 방식
- Commit 및 오류 처리
- 중복 및 재처리 방지 구조

3.2 데이터 저장 구조

다음 저장소를 분석한다.

Iceberg

- oes_data_stream 테이블
- oes_wafer_stream 테이블
- Database / Namespace
- 실제 Schema
- Partition
- 주요 컬럼
- 테이블 속성
- 데이터 적재 방식

Oracle

- 파일 파싱 디버깅용 테이블
- 파일 식별 Key
- 파싱 성공 및 실패 정보
- 실패 사유
- 데이터 조회 SQL
- oes_data_stream과 연결하는 Key

MinIO

- ic-sep/structured/oes_data_stream
- ic-sep/structured/oes_wafer_stream
- ic-sep/temp/checkpoint
- ic-sep/temp/fds

실제 설정과 코드에서 경로가 다르면 차이를 명시한다.

3.3 모니터링

현재 Grafana OES Dashboard에는 다음 정보가 존재한다.

- 두 Streaming Application의 Running 여부
- Consumer Lag
- 파싱 실패 파일 수
- 평균 파일 크기
- Batch당 처리 소요 시간
- Batch당 수신 파일 수
- Skip Count
- Download Count
- Parsing Count
- Iceberg 적재 Row Count

두 Streaming Application의 각 Panel이 어떤 Metric을 기준으로 표시되는지 조사한다.

또한 다음 시스템을 활용한 모니터링 방법을 조사한다.

- Spark UI
- Kubernetes 리소스 모니터링 Grafana Dashboard
- OpenSearch Logs
- Airflow UI

현재 OpenSearch Dashboards와 Grafana를 모두 사용하고 있으며 Grafana 중심으로 로그 조회를 통합하는 개선이 예정되어 있다. 미구현 기능은 현재 구현된 기능과 구분한다.

3.4 운영 및 장애 대응

실제 운영자가 수행하는 작업을 조사한다.

- Grafana Dashboard 점검
- 실패 데이터 확인
- Oracle 디버깅 테이블 조회
- 파일 Key를 이용한 데이터 추적
- OpenSearch 로그 검색
- Iceberg 적재 결과 확인
- Recovery Batch 결과 확인
- 로컬 재현 및 코드 수정
- Jenkins 재배포

실제 실행 가능한 SQL, CLI 명령어, API 호출 예제가 있다면 수집한다.

4. 개선 이력 조사

다음 두 가지는 실제 발생했던 문제 및 개선 사례다.

사례 1. Spark Greedy Partitioning

기존 파일 처리 구조에서 파일 크기 편차로 인해 Executor 간 작업량 불균형이 발생했다.

Greedy Partitioning을 적용하여 파일 크기 기반으로 작업을 분배했고 처리시간을 개선했다.

- 기존 처리시간: 약 2~15분
- 개선 후 처리시간: 2분 이내

실제 코드에서 구현 방식과 적용 전후 차이를 조사한다.

사례 2. Iceberg Maintenance 및 MinIO 부하

Iceberg Maintenance 작업 수행 중 MinIO Object 요청량이 증가하는 사례가 발생했다.

- Snapshot Expiration 관련 DeleteObject / ListObjects 증가
- Remove Orphan Files 수행 시 ListObjects 요청이 초당 약 500~700건 발생했던 사례

관련 설정, 실행 이력, 개선 내용을 확인할 수 있는 근거를 조사한다.

두 사례는 일반적인 장애 대응 매뉴얼과 분리하여 Improvement History로 기록한다.

5. 분석 결과 작성 규칙

모든 분석 결과는 다음 기준으로 작성한다.

- 실제 코드에서 확인된 내용과 기존에 제공된 정보를 구분한다.
- 코드에서 확인할 수 없는 내용을 추측하지 않는다.
- 존재하지 않는 Topic, URL, 테이블, Metric, DAG, 명령어를 생성하지 않는다.
- 불확실한 내용은 반드시 미확인으로 표시한다.
- 소스 파일 경로와 클래스명, 메서드명을 근거로 기록한다.
- 실행 주기 및 성능 수치는 근거가 확인되지 않으면 확정하지 않는다.
- 운영 절차와 개발 계획을 구분한다.
- 민감정보, 비밀번호, Token, 인증정보는 결과물에 출력하지 않는다.

6. 산출물

다음 내용을 포함하는 조사 보고서를 작성한다.

1. 시스템 전체 아키텍처
2. 두 Streaming Application 상세 구조
3. Kafka 및 외부 시스템 연계 구조
4. 데이터 처리 및 저장 구조
5. Oracle 디버깅 및 파일 추적 구조
6. Airflow DAG 전체 목록과 역할
7. Jenkins 배포 흐름
8. Grafana 및 로그 모니터링 구조
9. 운영자 점검 및 장애 대응 절차
10. Iceberg Maintenance 구조
11. 실제 개선 사례
12. 미확인 정보 목록
13. 문서 작성 전 사용자에게 확인해야 할 질문

분석 보고서는 Markdown으로 작성한다.

최종 운영 매뉴얼은 아직 작성하지 않는다.

분석 결과가 불완전하더라도 작업을 중단하지 말고, 확인 가능한 범위와 미확인 범위를 구분하여 보고한다.
