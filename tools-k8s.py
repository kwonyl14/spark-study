
"""
title: Kubernetes Pod 조회
author: OES
version: 0.1.0
description: kubeconfig를 사용하여 Kubernetes Pod 목록을 조회한다.
"""

from kubernetes import client, config
from kubernetes.config.config_exception import ConfigException


class Tools:

    def get_pods(
        self,
        namespace: str = "default"
    ) -> str:
        """
        지정한 Kubernetes Namespace의 Pod 목록을 조회한다.

        :param namespace: 조회할 Namespace
        :return: Pod 목록과 상태
        """

        try:
            # Docker 컨테이너에 마운트한 kubeconfig 사용
            config.load_kube_config(
                config_file="/root/.kube/config"
            )

            # Kubernetes Core API
            v1 = client.CoreV1Api()

            # 지정 Namespace의 Pod 목록 조회
            result = v1.list_namespaced_pod(
                namespace=namespace,
                _request_timeout=10
            )

            if not result.items:
                return f"Namespace '{namespace}'에 Pod가 없습니다."

            rows = []

            for pod in result.items:
                name = pod.metadata.name
                status = pod.status.phase or "Unknown"
                node = pod.spec.node_name or "-"
                ip = pod.status.pod_ip or "-"

                container_statuses = (
                    pod.status.container_statuses or []
                )

                ready = sum(
                    1 for c in container_statuses if c.ready
                )
                total = len(container_statuses)

                restarts = sum(
                    c.restart_count for c in container_statuses
                )

                rows.append({
                    "name": name,
                    "status": status,
                    "ready": f"{ready}/{total}",
                    "restarts": restarts,
                    "node": node,
                    "ip": ip
                })

            output = [
                f"Namespace: {namespace}",
                f"Total Pods: {len(rows)}",
                "",
                "| Pod | Status | Ready | Restarts | Node | IP |",
                "|---|---|---|---:|---|---|"
            ]

            for p in rows:
                output.append(
                    f"| {p['name']} "
                    f"| {p['status']} "
                    f"| {p['ready']} "
                    f"| {p['restarts']} "
                    f"| {p['node']} "
                    f"| {p['ip']} |"
                )

            return "\n".join(output)

        except ConfigException as e:
            return f"kubeconfig 설정 오류: {str(e)}"

        except Exception as e:
            return f"Kubernetes API 조회 실패: {type(e).__name__}: {str(e)}"
