Task 5. OES Operations Handbook 품질 검증 및 사내 표준 템플릿 완성

1. 목적

작성된 OES Operations Handbook의 기술적 정확성, 문서 완성도, 운영 활용성을 검증한다.

추가로 다른 시스템에서도 동일한 디자인과 작성 규칙을 적용할 수 있도록 표준 템플릿과 작성 가이드를 완성한다.

2. 기술적 사실 검증

다음 사항을 실제 소스 코드 및 설정과 대조한다.

Architecture

- 두 Streaming Application이 정확히 구분되어 있는가?
- Kafka 메시지 수신부터 Iceberg 적재까지 흐름이 정확한가?
- EDS, FDS, MinIO의 역할이 올바르게 표현되었는가?
- Wafer Information Join 조건이 정확한가?
- wafer_datetime 대체값 처리가 정확한가?

Deployment

- Jenkins CI 절차가 실제와 일치하는가?
- Git Sync 대상과 Image Tag 변경 방식이 정확한가?
- 기존 Application 중지 및 재기동 과정이 정확한가?
- Spark CR 상태 확인 및 제출 과정이 정확한가?

Data Management

- Topic과 Consumer 설정이 정확한가?
- Checkpoint 경로가 정확한가?
- Iceberg 테이블 Schema가 실제와 일치하는가?
- Oracle 파일 식별 Key가 정확한가?
- Oracle, OpenSearch, Iceberg 간 데이터 추적 방법이 정확한가?

Monitoring

- 실제 존재하는 Grafana Panel만 작성했는가?
- Metric 이름과 단위가 정확한가?
- 미구축된 Dashboard를 구축 완료로 표현하지 않았는가?
- Spark UI에서 실제 확인 가능한 정보를 설명했는가?
- Recovery Batch와 Application Recovery가 명확히 구분되었는가?

Maintenance

- 네 가지 Maintenance 작업이 모두 설명되었는가?
- 실행 주기가 실제 DAG와 일치하는가?
- 실제 설정과 실행 순서를 정확하게 표현했는가?
- MinIO 요청 부하와 관련된 주의사항이 포함되었는가?

3. 운영 안전성 검증

특히 다음 사항을 집중적으로 확인한다.

- Checkpoint 임의 삭제 및 변경 위험
- Kafka Offset 변경 위험
- Iceberg Snapshot 삭제 위험
- Remove Orphan Files 실행 조건
- 데이터 중복 적재 가능성
- Recovery Batch 재처리 범위
- Application 중지 및 재기동 시 영향
- 운영 명령어 실행 권한 및 사전 조건

위험한 작업에는 사전 확인과 검증 절차를 반드시 포함한다.

실제 승인 절차가 확인되지 않았다면 임의로 승인 체계를 작성하지 않는다.

4. Markdown 검증

모든 Markdown 파일을 확인한다.

- 제목 계층 일관성
- 목차 링크
- 내부 문서 링크
- 상대 이미지 경로
- Mermaid 문법
- 코드 블록 언어
- 표 렌더링
- GIF 참조 경로
- 깨진 링크
- 존재하지 않는 이미지
- 중복 내용
- 미완성 Placeholder

Mermaid는 가능한 경우 실제 렌더링을 검증한다.

렌더링 검증이 불가능하다면 문법 검사 결과와 실제 렌더링 검증 여부를 구분한다.

5. 문서 가독성 검증

다음 기준으로 문서를 평가한다.

- 첫 화면에서 시스템 목적을 이해할 수 있는가?
- 두 Streaming Application의 차이를 쉽게 이해할 수 있는가?
- 데이터 처리 흐름을 다이어그램만으로 상당 부분 이해할 수 있는가?
- 운영자가 일상 점검 순서를 쉽게 따라갈 수 있는가?
- 실패한 파일을 Key 기반으로 추적할 수 있는가?
- 장애 발생 시 관련 문서로 빠르게 이동할 수 있는가?
- 불필요하게 긴 문단이 없는가?
- 같은 정보를 여러 챕터에서 중복 설명하지 않는가?

문제점이 발견되면 직접 수정한다.

6. 사내 공통 템플릿 최종 완성

OES에 종속된 내용을 제거하고 모든 시스템에 적용할 수 있는 표준 문서 세트를 완성한다.

다음 파일을 작성한다.

1. "STANDARD_OPERATIONS_DOCUMENTATION_GUIDE.md"
2. "STANDARD_OPERATIONS_TEMPLATE.md"
3. "templates/overview-template.md"
4. "templates/architecture-template.md"
5. "templates/deployment-template.md"
6. "templates/data-management-template.md"
7. "templates/monitoring-template.md"
8. "templates/operation-template.md"
9. "templates/troubleshooting-template.md"
10. "templates/maintenance-template.md"
11. "templates/appendix-template.md"

공통 필수 항목과 시스템별 선택 항목을 구분한다.

다른 시스템 담당자가 해당 템플릿에 시스템 정보를 입력하면 동일한 디자인과 문서 구조의 운영 매뉴얼을 만들 수 있어야 한다.

7. 최종 산출물

다음 항목을 포함하는 최종 검수 보고서를 작성한다.

- 전체 문서 목록
- 검증 완료 항목
- 검증되지 않은 항목
- 사용자 추가 입력이 필요한 항목
- 이미지 삽입이 필요한 위치
- 기술적 오류 수정 내역
- 문서 품질 개선 내역
- 향후 개선 권장 사항

최종 결과는 운영 매뉴얼과 사내 공통 표준 문서가 서로 독립적으로 재사용 가능한 상태여야 한다.
