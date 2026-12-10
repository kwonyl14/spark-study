
"""
title: OES SkipFilter Search
author: Open WebUI
description: OES Parsing Streaming Executor의 SkipFilter 로그를 시간, Vendor, 파일명, Executor 조건으로 검색
requirements: kubernetes
version: 4.0.0
"""

import re
import json
import asyncio

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from kubernetes import client, config
from kubernetes.client.rest import ApiException


class Tools:

    def __init__(self):
        self.kubeconfig_path = "/root/.kube/config"
        self.namespace = "app-smartbig"
        self.pod_prefix = "oes-parsing-stream-"
        self.log_keyword = "SkipFilter"
        self.timezone = ZoneInfo("Asia/Seoul")

        self.allowed_vendors = {
            "HITACHI", "AMAT", "LAM", "TEL"
        }

    def _get_api(self):
        """Kubernetes API 초기화"""

        config.load_kube_config(
            config_file=self.kubeconfig_path
        )

        return client.CoreV1Api()

    def _parse_datetime(self, value):
        """
        입력된 날짜 문자열을 datetime으로 변환.
        시간대가 없으면 KST로 간주한다.
        """

        if not value:
            return None

        try:
            dt = datetime.fromisoformat(
                value.strip().replace("Z", "+00:00")
            )

            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=self.timezone)

            return dt.astimezone(timezone.utc)

        except ValueError:
            raise ValueError(
                f"잘못된 날짜 형식: {value}. "
                "예: 2026-12-10 09:00:00"
            )

    def _parse_timestamp(self, line):
        """로그 타임스탬프를 KST로 변환"""

        match = re.match(
            r"^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2}))\s+(.*)$",
            line
        )

        if not match:
            return None, None, line

        try:
            dt = datetime.fromisoformat(
                match.group(1).replace("Z", "+00:00")
            )

            utc_dt = dt.astimezone(timezone.utc)
            kst_dt = utc_dt.astimezone(self.timezone)

            return (
                utc_dt,
                kst_dt.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
                match.group(2)
            )

        except ValueError:
            return None, None, match.group(2)

    def _extract_filenames(self, message):
        """
        SkipFilter 로그에서 파일명 후보 추출.
        """

        patterns = [
            re.compile(
                r"""(?:file[_\s-]*name|filename|file)\s*[=:]\s*["']?([^"'\s,;]+)""",
                re.IGNORECASE
            ),
            re.compile(
                r"""["']([^"']+\.[a-zA-Z0-9]{1,10})["']"""
            )
        ]

        filenames = []

        for pattern in patterns:
            filenames.extend(pattern.findall(message))

        if not filenames:
            filenames = re.findall(
                r"""[^\s"'<>|,;]+\.[a-zA-Z0-9]{1,10}""",
                message
            )

        result = []

        for filename in filenames:

            filename = filename.strip().strip(
                "'\"[](){}"
            )

            if filename and filename not in result:
                result.append(filename)

        return result

    def _parse_executor_numbers(self, value):
        """
        Executor 번호 입력을 정수 집합으로 변환.

        지원:
        4
        1-10
        1,3,5
        1-5,8,10-12
        """

        if value is None or value == "":
            return None

        if isinstance(value, int) and not isinstance(value, bool):
            return {value}

        if not isinstance(value, str):
            raise ValueError(
                "executor_numbers는 문자열 또는 정수여야 합니다."
            )

        result = set()

        for part in value.replace(" ", "").split(","):

            if not part:
                continue

            if "-" in part:

                numbers = part.split("-")

                if len(numbers) != 2:
                    raise ValueError(
                        f"잘못된 Executor 범위: {part}"
                    )

                start, end = map(int, numbers)

                if start > end:
                    raise ValueError(
                        f"Executor 범위 오류: {part}"
                    )

                if end - start > 99:
                    raise ValueError(
                        "한 번에 최대 100개 Executor까지 지정할 수 있습니다."
                    )

                result.update(range(start, end + 1))

            else:
                result.add(int(part))

        if not result or min(result) < 0:
            raise ValueError(
                "올바른 Executor 번호를 입력하세요."
            )

        return result

    def _get_executor_pods(self, api, executor_numbers):
        """대상 Executor Pod 검색"""

        pods = api.list_namespaced_pod(
            namespace=self.namespace,
            _request_timeout=(5, 30)
        )

        result = []

        for pod in pods.items:

            name = pod.metadata.name or ""

            match = re.match(
                r"^oes-parsing-stream-.+-exec-(\d+)$",
                name
            )

            if not match:
                continue

            executor_number = int(match.group(1))

            if (
                executor_numbers is not None
                and executor_number not in executor_numbers
            ):
                continue

            result.append({
                "name": name,
                "executor_number": executor_number,
                "containers": [
                    c.name
                    for c in (pod.spec.containers or [])
                ],
                "phase": pod.status.phase
            })

        return sorted(
            result,
            key=lambda x: x["executor_number"]
        )

    def _read_pod_log(
        self,
        api,
        pod_name,
        container_name,
        lookback_minutes,
        start_time,
        end_time,
        vendor,
        filename_keyword
    ):
        """
        Pod 로그 조회 및 Python 필터링.
        """

        kwargs = {
            "name": pod_name,
            "namespace": self.namespace,
            "timestamps": True,
            "_request_timeout": (5, 60)
        }

        if start_time:
            kwargs["since_time"] = start_time

        else:
            kwargs["since_seconds"] = lookback_minutes * 60

        if container_name:
            kwargs["container"] = container_name

        log_text = api.read_namespaced_pod_log(
            **kwargs
        )

        matched_logs = []

        for line in log_text.splitlines():

            # 1. SkipFilter 로그만 검색
            if self.log_keyword.lower() not in line.lower():
                continue

            utc_dt, kst_text, message = self._parse_timestamp(
                line
            )

            # 타임스탬프가 없는 로그는 절대 시간 필터링이 불가능하므로 제외
            if start_time and utc_dt is None:
                continue

            # 2. 지정된 종료 시각 이후 로그 제외
            if end_time and utc_dt and utc_dt > end_time:
                continue

            # 3. Vendor 필터
            if vendor and vendor.lower() not in line.lower():
                continue

            # 4. 파일명 추출
            filenames = self._extract_filenames(message)

            # 5. 파일명 키워드 필터
            if filename_keyword:

                filenames = [
                    filename
                    for filename in filenames
                    if filename_keyword.lower() in filename.lower()
                ]

                if not filenames:
                    continue

            matched_logs.append({
                "timestamp_kst": kst_text,
                "filenames": filenames,
                "log": message
            })

        return matched_logs

    async def search_oes_skip_logs(
        self,
        lookback_minutes: int = 30,
        vendor: str = "",
        filename_keyword: str = "",
        executor_numbers: str = "",
        start_time: str = "",
        end_time: str = "",
        max_concurrency: int = 10,
        max_results: int = 100
    ) -> str:
        """
        OES Parsing Streaming의 SkipFilter 로그 검색 Tool.

        사용자가 OES 파싱 Skip 파일 조회, Vendor별 Skip 조회,
        특정 장비 파일 조회, Executor별 로그 조회 등을 요청하면 호출한다.

        시간 조건:
        - 기본값: 최근 30분
        - 최근 N분 요청: lookback_minutes 사용
        - 특정 시작/종료 시간 요청: start_time, end_time 사용
        - 날짜와 시간은 KST 기준으로 해석한다.
        - 절대 시간 검색은 두 시간 모두 지정해야 한다.

        Vendor 조건:
        - HITACHI, AMAT, LAM, TEL 중 하나
        - 로그 원문에 Vendor 문자열이 포함된 경우만 반환한다.

        파일명 조건:
        - filename_keyword가 파일명에 포함된 로그만 반환한다.
        - 대소문자를 구분하지 않는다.

        Executor 조건:
        - executor_numbers="4": 4번 Executor만 조회
        - executor_numbers="1-10": 1~10번 조회
        - executor_numbers="1,3,5": 지정한 Executor만 조회
        - 생략하면 모든 Executor를 조회한다.

        고정 조건:
        - Namespace: app-smartbig
        - Pod: oes-parsing-stream-*-exec-*
        - 로그 키워드: SkipFilter

        :param lookback_minutes: 최근 조회 시간(분), 기본 30분.
        :param vendor: HITACHI, AMAT, LAM, TEL.
        :param filename_keyword: 파일명에 포함할 검색 문자열.
        :param executor_numbers: Executor 번호 또는 범위.
        :param start_time: 조회 시작 시각(KST).
        :param end_time: 조회 종료 시각(KST).
        :param max_concurrency: 동시 조회 개수(1~20).
        :param max_results: 반환할 최대 로그 건수(1~300).
        """

        try:

            # 파라미터 검증
            if (
                not isinstance(lookback_minutes, int)
                or isinstance(lookback_minutes, bool)
                or not 1 <= lookback_minutes <= 1440
            ):
                raise ValueError(
                    "lookback_minutes는 1~1440 정수여야 합니다."
                )

            if (
                not isinstance(max_concurrency, int)
                or isinstance(max_concurrency, bool)
                or not 1 <= max_concurrency <= 20
            ):
                raise ValueError(
                    "max_concurrency는 1~20이어야 합니다."
                )

            if (
                not isinstance(max_results, int)
                or isinstance(max_results, bool)
                or not 1 <= max_results <= 300
            ):
                raise ValueError(
                    "max_results는 1~300이어야 합니다."
                )

            vendor = vendor.strip().upper()

            if vendor and vendor not in self.allowed_vendors:
                raise ValueError(
                    "Vendor는 HITACHI, AMAT, LAM, TEL 중 하나여야 합니다."
                )

            filename_keyword = filename_keyword.strip()

            # 시간 조건
            if bool(start_time) != bool(end_time):
                raise ValueError(
                    "start_time과 end_time은 함께 지정해야 합니다."
                )

            start_utc = self._parse_datetime(start_time)
            end_utc = self._parse_datetime(end_time)

            if start_utc and end_utc:

                if start_utc >= end_utc:
                    raise ValueError(
                        "시작 시각은 종료 시각보다 빨라야 합니다."
                    )

                now_utc = datetime.now(timezone.utc)

                if end_utc > now_utc:
                    raise ValueError(
                        "종료 시각에 미래 시간을 지정할 수 없습니다."
                    )

            # Executor 번호
            selected_executors = (
                self._parse_executor_numbers(executor_numbers)
            )

            # Kubernetes API
            api = await asyncio.to_thread(
                self._get_api
            )

            # Executor Pod 조회
            pods = await asyncio.to_thread(
                self._get_executor_pods,
                api,
                selected_executors
            )

            if not pods:
                return json.dumps({
                    "success": True,
                    "message": "조건에 맞는 Executor Pod가 없습니다.",
                    "namespace": self.namespace,
                    "executor_count": 0,
                    "files": [],
                    "logs": [],
                    "failures": []
                }, ensure_ascii=False, indent=2)

            semaphore = asyncio.Semaphore(
                max_concurrency
            )

            async def fetch_one(pod, container):

                async with semaphore:

                    try:

                        logs = await asyncio.to_thread(
                            self._read_pod_log,
                            api,
                            pod["name"],
                            container,
                            lookback_minutes,
                            start_utc,
                            end_utc,
                            vendor,
                            filename_keyword
                        )

                        return {
                            "pod": pod["name"],
                            "executor_number": pod["executor_number"],
                            "container": container,
                            "success": True,
                            "logs": logs
                        }

                    except ApiException as e:

                        return {
                            "pod": pod["name"],
                            "executor_number": pod["executor_number"],
                            "container": container,
                            "success": False,
                            "error": "Kubernetes API error",
                            "status_code": e.status,
                            "detail": str(e.reason),
                            "logs": []
                        }

                    except Exception as e:

                        return {
                            "pod": pod["name"],
                            "executor_number": pod["executor_number"],
                            "container": container,
                            "success": False,
                            "error": type(e).__name__,
                            "detail": str(e),
                            "logs": []
                        }

            # Executor별 병렬 조회
            tasks = []

            for pod in pods:

                containers = pod["containers"] or [None]

                for container in containers:

                    tasks.append(
                        fetch_one(pod, container)
                    )

            results = await asyncio.gather(*tasks)

            # 조회 결과 집계
            failed = []
            matched_logs = []

            for result in results:

                if result["success"]:

                    for entry in result["logs"]:

                        matched_logs.append({
                            "pod": result["pod"],
                            "executor_number": result["executor_number"],
                            "container": result["container"],
                            **entry
                        })

                else:

                    failed.append({
                        "pod": result["pod"],
                        "executor_number": result["executor_number"],
                        "container": result["container"],
                        "error": result.get("error"),
                        "status_code": result.get("status_code"),
                        "detail": result.get("detail")
                    })

            # 파일명별 집계
            file_map = {}

            for entry in matched_logs:

                for filename in entry["filenames"]:

                    if filename not in file_map:

                        file_map[filename] = {
                            "filename": filename,
                            "log_count": 0,
                            "executors": set(),
                            "first_seen": [],
                            "last_seen": []
                        }

                    item = file_map[filename]

                    item["log_count"] += 1

                    item["executors"].add(
                        entry["executor_number"]
                    )

                    if entry["timestamp_kst"]:

                        item["first_seen"].append(
                            entry["timestamp_kst"]
                        )

                        item["last_seen"].append(
                            entry["timestamp_kst"]
                        )

            files = []

            for item in file_map.values():

                timestamps = sorted(
                    item["first_seen"]
                )

                files.append({
                    "filename": item["filename"],
                    "log_count": item["log_count"],
                    "executors": sorted(
                        item["executors"]
                    ),
                    "first_seen_kst": (
                        timestamps[0] if timestamps else None
                    ),
                    "last_seen_kst": (
                        timestamps[-1] if timestamps else None
                    )
                })

            files.sort(
                key=lambda x: x["filename"]
            )

            # 최신 로그 순으로 정렬
            matched_logs.sort(
                key=lambda x: x["timestamp_kst"] or "",
                reverse=True
            )

            # 반환 로그 개수 제한
            returned_logs = matched_logs[:max_results]

            # 시간 조건 표시
            if start_utc:

                time_condition = {
                    "start_time_kst": start_utc.astimezone(
                        self.timezone
                    ).isoformat(),
                    "end_time_kst": end_utc.astimezone(
                        self.timezone
                    ).isoformat()
                }

            else:

                time_condition = {
                    "lookback_minutes": lookback_minutes
                }

            response = {
                "success": len(failed) == 0,
                "partial_success": (
                    len(failed) > 0
                    and len(results) > len(failed)
                ),
                "namespace": self.namespace,
                "keyword": self.log_keyword,
                "vendor": vendor or "ALL",
                "filename_keyword": filename_keyword or "ALL",
                "executor_filter": (
                    sorted(selected_executors)
                    if selected_executors is not None
                    else "ALL"
                ),
                "time_condition": time_condition,
                "timezone": "Asia/Seoul",
                "executor_count": len(pods),
                "container_query_count": len(results),
                "successful_query_count": (
                    len(results) - len(failed)
                ),
                "failed_query_count": len(failed),
                "matched_log_count": len(matched_logs),
                "returned_log_count": len(returned_logs),
                "truncated": len(matched_logs) > max_results,
                "skipped_file_count": len(files),
                "files": files,
                "logs": returned_logs,
                "failures": failed
            }

            return json.dumps(
                response,
                ensure_ascii=False,
                indent=2
            )

        except Exception as e:

            return json.dumps({
                "success": False,
                "error": type(e).__name__,
                "detail": str(e)
            }, ensure_ascii=False, indent=2)
