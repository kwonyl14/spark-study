Task 2. OES Operations Handbook 사용자 확인 정보 수집

1단계에서 작성한 OES 시스템 분석 보고서를 기반으로 최종 운영 매뉴얼에 필요한 사용자 확인 정보를 수집한다.

1. 목적

소스 코드 및 설정에서 확인할 수 없는 운영 정보를 식별하고 사용자에게 확인 요청을 작성한다.

코드에서 이미 확인한 정보를 다시 질문하지 않는다.

2. 확인 대상

2.1 접속 URL

다음 항목의 접속 주소가 필요한지 확인한다.

- Grafana OES Dashboard
- Grafana Infrastructure Dashboard
- Grafana OpenSearch Logs Dashboard
- Spark UI
- Airflow
- Jenkins
- OpenSearch Dashboards
- 사내 Git 저장소
- 기타 운영 도구

각 URL은 사용자가 직접 입력할 수 있도록 빈 입력 항목으로 제공한다.

2.2 Dashboard 이미지

실제 화면 캡처가 필요한 위치를 식별한다.

각 이미지마다 다음 정보를 제공한다.

- 이미지 파일명
- 저장 경로
- 캡처할 Dashboard
- 반드시 포함해야 할 Panel
- 이미지가 필요한 이유
- 문서에서 삽입될 위치

특히 다음 이미지를 우선 검토한다.

1. OES 전체 Grafana Dashboard
2. oes_data_stream 관련 Panel
3. oes_wafer_stream 관련 Panel
4. Consumer Lag Panel
5. Batch Duration 및 파일 처리량 Panel
6. Parsing Failure 및 Iceberg Row Count Panel
7. OpenSearch 로그 조회 화면
8. Infrastructure Resource Monitoring
9. Spark UI의 Streaming 및 Batch 처리 화면
10. Airflow DAG 실행 화면
11. Jenkins 배포 화면

중복되거나 정보 가치가 낮은 이미지는 요청하지 않는다.

2.3 운영 기준

다음 정보가 코드나 설정에서 확인되지 않는 경우에만 질문한다.

- Consumer Lag 정상 기준
- Batch Duration 정상 기준
- 파싱 실패 건수의 허용 범위
- Recovery Batch의 재처리 대상 기준
- 재처리 실패 시 운영자 조치
- Application Recovery가 실패할 경우의 대응
- 데이터 정합성 검증 기준

운영자가 임의로 실행하면 안 되는 작업과 승인 절차도 확인한다.

2.4 장애 및 개선 사례

실제 운영에서 발생했던 문제와 개선 사항 중 추가 자료가 필요한 항목을 확인한다.

현재 확정된 두 개선 사례는 다음과 같다.

- Greedy Partitioning 적용
- Iceberg Maintenance에 따른 MinIO 요청 부하

두 사례는 개선 이력으로 기록하며 실제 장애 대응 사례로 잘못 분류하지 않는다.

3. 질문 작성 규칙

- 질문은 한 번에 취합하여 제공한다.
- 각 질문에는 필요한 이유를 설명한다.
- 코드 분석으로 확인 가능한 항목은 제외한다.
- 필수 정보와 선택 정보를 구분한다.
- 사용자가 모르는 항목은 미확인으로 남겨도 되도록 한다.
- 비밀번호, Token, 계정 인증정보를 요청하지 않는다.

4. 산출물

다음 두 파일을 작성한다.

1. "USER_INPUT_REQUIRED.md"
2. "SCREENSHOT_CHECKLIST.md"

사용자가 두 파일을 직접 수정하거나 내용을 답변하면 이후 단계에서 반영한다.

아직 최종 운영 매뉴얼은 작성하지 않는다.
