
"""
title: OES SkipFilter Log Analyzer
author: Open WebUI
description: OES Parsing Executor 전체에서 지정된 시간 범위의 SkipFilter 로그를 수집하고 파일명을 추출
requirements: kubernetes
version: 3.0.0
"""

import re
import json
import asyncio

from datetime import datetime
from zoneinfo import ZoneInfo

from kubernetes import client, config
from kubernetes.client.rest import ApiException


class Tools:

    def __init__(self):
        self.kubeconfig_path = "/root/.kube/config"
        self.namespace = "app-smartbig"
        self.pod_prefix = "oes-parsing-stream-"
        self.log_keyword = "SkipFilter"

    def _get_api(self):
        """Kubernetes API 초기화"""
        config.load_kube_config(
            config_file=self.kubeconfig_path
        )
        return client.CoreV1Api()

    def _parse_timestamp(self, line):
        """
        Kubernetes 로그 타임스탬프를 KST로 변환한다.
        timestamps=True 옵션으로 반환되는 RFC3339 형식 처리.
        """

        match = re.match(
            r"^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2}))\s+(.*)$",
            line
        )

        if not match:
            return None, line

        timestamp_text = match.group(1)
        message = match.group(2)

        try:
            dt = datetime.fromisoformat(
                timestamp_text.replace("Z", "+00:00")
            )

            kst = dt.astimezone(
                ZoneInfo("Asia/Seoul")
            )

            return (
                kst.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
                message
            )

        except Exception:
            return None, message

    def _extract_filenames(self, message):
        """
        SkipFilter 로그에서 파일명 후보 추출.
        실제 로그 형식에 따라 정규식 조정 가능.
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

        for name in filenames:
            name = name.strip().strip("'\"[](){}")

            if name and name not in result:
                result.append(name)

        return result

    def _get_executor_pods(self, api):
        """
        OES Parsing Executor Pod 목록 조회.
        """

        pods = api.list_namespaced_pod(
            namespace=self.namespace,
            _request_timeout=(5, 30)
        )

        result = []

        for pod in pods.items:

            name = pod.metadata.name or ""

            if (
                name.startswith(self.pod_prefix)
                and "-exec-" in name
            ):
                result.append({
                    "name": name,
                    "containers": [
                        c.name
                        for c in (pod.spec.containers or [])
                    ],
                    "phase": pod.status.phase
                })

        return result

    def _read_pod_log(
        self,
        api,
        pod_name,
        container_name,
        lookback_seconds
    ):
        """
        지정한 Executor의 최근 N초 로그 조회.
        SkipFilter가 포함된 로그만 반환한다.
        """

        kwargs = {
            "name": pod_name,
            "namespace": self.namespace,
            "since_seconds": lookback_seconds,
            "timestamps": True,
            "_request_timeout": (5, 60)
        }

        if container_name:
            kwargs["container"] = container_name

        log_text = api.read_namespaced_pod_log(
            **kwargs
        )

        matched_logs = []

        for line in log_text.splitlines():

            if self.log_keyword not in line:
                continue

            timestamp_kst, message = self._parse_timestamp(
                line
            )

            filenames = self._extract_filenames(message)

            matched_logs.append({
                "timestamp_kst": timestamp_kst,
                "filenames": filenames,
                "log": message
            })

        return matched_logs

    async def get_oes_skipped_files(
        self,
        lookback_minutes: int = 30,
        max_concurrency: int = 10
    ) -> str:
        """
        OES Parsing Streaming의 모든 Executor Pod를 검색하여
        지정된 시간 범위의 SkipFilter 로그와 파일명을 조회한다.

        Namespace: app-smartbig (고정)
        Pod pattern: oes-parsing-stream-*-exec-*
        Log keyword: SkipFilter
        Time range: lookback_minutes (기본 30분)
        Timezone: Asia/Seoul

        :param lookback_minutes: 현재 시점 기준 과거 조회 시간(분).
                                 1~1440 범위, 기본값 30.
        :param max_concurrency: 동시 로그 조회 개수.
                                1~20 범위, 기본값 10.
        """

        # 파라미터 검증
        if (
            not isinstance(lookback_minutes, int)
            or isinstance(lookback_minutes, bool)
        ):
            return json.dumps({
                "success": False,
                "error": "lookback_minutes는 정수여야 합니다."
            }, ensure_ascii=False)

        if not 1 <= lookback_minutes <= 1440:
            return json.dumps({
                "success": False,
                "error": "조회 시간은 1~1440분 사이여야 합니다."
            }, ensure_ascii=False)

        if (
            not isinstance(max_concurrency, int)
            or isinstance(max_concurrency, bool)
        ):
            return json.dumps({
                "success": False,
                "error": "max_concurrency는 정수여야 합니다."
            }, ensure_ascii=False)

        if not 1 <= max_concurrency <= 20:
            return json.dumps({
                "success": False,
                "error": "max_concurrency는 1~20 사이여야 합니다."
            }, ensure_ascii=False)

        lookback_seconds = lookback_minutes * 60

        try:

            # Kubernetes API 초기화
            api = await asyncio.to_thread(
                self._get_api
            )

            # Executor Pod 검색
            pods = await asyncio.to_thread(
                self._get_executor_pods,
                api
            )

            if not pods:
                return json.dumps({
                    "success": True,
                    "message": "대상 OES Executor Pod가 없습니다.",
                    "namespace": self.namespace,
                    "executor_count": 0,
                    "skipped_file_count": 0,
                    "files": [],
                    "logs": []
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
                            lookback_seconds
                        )

                        return {
                            "pod": pod["name"],
                            "container": container,
                            "success": True,
                            "matched_count": len(logs),
                            "logs": logs
                        }

                    except ApiException as e:

                        return {
                            "pod": pod["name"],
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
                            "container": container,
                            "success": False,
                            "error": type(e).__name__,
                            "detail": str(e),
                            "logs": []
                        }

            # 모든 Executor 컨테이너 병렬 조회
            tasks = []

            for pod in pods:

                containers = pod["containers"] or [None]

                for container in containers:
                    tasks.append(
                        fetch_one(pod, container)
                    )

            results = await asyncio.gather(*tasks)

            all_logs = []
            failed = []

            for result in results:

                if result["success"]:
                    all_logs.extend(result["logs"])

                else:
                    failed.append({
                        "pod": result["pod"],
                        "container": result["container"],
                        "error": result.get("error"),
                        "status_code": result.get("status_code"),
                        "detail": result.get("detail")
                    })

            # 파일명별 발생 정보 집계
            file_map = {}

            for result in results:

                if not result["success"]:
                    continue

                for entry in result["logs"]:

                    for filename in entry["filenames"]:

                        if filename not in file_map:
                            file_map[filename] = {
                                "filename": filename,
                                "count": 0,
                                "executors": set(),
                                "timestamps_kst": []
                            }

                        item = file_map[filename]

                        item["count"] += 1

                        item["executors"].add(
                            result["pod"]
                        )

                        if entry["timestamp_kst"]:
                            item["timestamps_kst"].append(
                                entry["timestamp_kst"]
                            )

            files = []

            for item in file_map.values():

                timestamps = sorted(
                    item["timestamps_kst"]
                )

                files.append({
                    "filename": item["filename"],
                    "log_count": item["count"],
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

            # 최종 결과
            response = {
                "success": len(failed) == 0,
                "partial_success": (
                    len(failed) > 0
                    and len(results) > len(failed)
                ),
                "namespace": self.namespace,
                "keyword": self.log_keyword,
                "lookback_minutes": lookback_minutes,
                "timezone": "Asia/Seoul",
                "executor_count": len(pods),
                "container_query_count": len(results),
                "successful_query_count": (
                    len(results) - len(failed)
                ),
                "failed_query_count": len(failed),
                "matched_log_count": len(all_logs),
                "skipped_file_count": len(files),
                "files": files,
                "logs": [
                    {
                        "pod": result["pod"],
                        "container": result["container"],
                        **entry
                    }
                    for result in results
                    if result["success"]
                    for entry in result["logs"]
                ],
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
