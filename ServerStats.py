from fastapi import FastAPI
import psutil
import docker
import threading
import time
from datetime import datetime

app = FastAPI()

docker_client = docker.from_env()

# -----------------------------
# GPU support
# -----------------------------

try:
    import pynvml

    pynvml.nvmlInit()
    gpu_available = True

except Exception:
    gpu_available = False


# -----------------------------
# Cached data
# -----------------------------

cached_system = {}
cached_gpu = {}
cached_containers = []


# -----------------------------
# Collectors
# -----------------------------

def get_gpu_stats():

    if not gpu_available:
        return {
            "available": False
        }

    try:
        handle = pynvml.nvmlDeviceGetHandleByIndex(0)

        utilization = pynvml.nvmlDeviceGetUtilizationRates(
            handle
        )

        memory = pynvml.nvmlDeviceGetMemoryInfo(
            handle
        )

        return {
            "available": True,
            "gpu_percent": utilization.gpu,
            "gpu_memory_percent": round(
                (memory.used / memory.total) * 100,
                2
            ),
            "gpu_memory_used_mb": round(
                memory.used / 1024 / 1024,
                2
            ),
            "gpu_memory_total_mb": round(
                memory.total / 1024 / 1024,
                2
            )
        }

    except Exception as e:
        return {
            "available": False,
            "error": str(e)
        }


def get_container_stats():

    result = []

    try:
        containers = docker_client.containers.list()

        for container in containers:

            stats = container.stats(stream=False)

            mem_usage = stats["memory_stats"].get(
                "usage",
                0
            )

            mem_limit = stats["memory_stats"].get(
                "limit",
                1
            )

            mem_percent = round(
                (mem_usage / mem_limit) * 100,
                2
            )

            result.append({
                "name": container.name,
                "status": container.status,
                "memory_mb": round(
                    mem_usage / 1024 / 1024,
                    2
                ),
                "memory_percent": mem_percent
            })

    except Exception as e:

        result.append({
            "error": str(e)
        })

    return result


# -----------------------------
# Background workers
# -----------------------------

def system_worker():

    global cached_system

    while True:

        try:

            ram = psutil.virtual_memory()

            cached_system = {
                "timestamp": datetime.now().isoformat(),

                "cpu_percent": psutil.cpu_percent(),

                "ram_percent": ram.percent,

                "ram_used_gb": round(
                    ram.used / 1024**3,
                    2
                ),

                "ram_total_gb": round(
                    ram.total / 1024**3,
                    2
                )
            }

        except Exception as e:

            cached_system = {
                "error": str(e)
            }

        time.sleep(1)


def gpu_worker():

    global cached_gpu

    while True:

        cached_gpu = get_gpu_stats()

        time.sleep(3)


def container_worker():

    global cached_containers

    while True:

        cached_containers = get_container_stats()

        time.sleep(10)


# -----------------------------
# Startup
# -----------------------------

@app.on_event("startup")
def startup_event():

    threading.Thread(
        target=system_worker,
        daemon=True
    ).start()

    threading.Thread(
        target=gpu_worker,
        daemon=True
    ).start()

    threading.Thread(
        target=container_worker,
        daemon=True
    ).start()


# -----------------------------
# API
# -----------------------------

@app.get("/")
def server_stats():

    return {
        **cached_system,

        "gpu": cached_gpu,

        "containers": cached_containers
    }