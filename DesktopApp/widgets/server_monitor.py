import tkinter as tk
import requests
import threading


SERVER_STATS_URL = "http://192.168.68.204:4999/"


class ServerMonitorFrame(tk.Frame):

    def __init__(self, parent, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)

        self.running = True

        self.cpu_var = tk.StringVar(value="CPU: --")
        self.ram_var = tk.StringVar(value="RAM: --")
        self.cpu_status_var = tk.StringVar(value="🟢 Cool")
        self.gpu_var = tk.StringVar(value="GPU: --")
        self.vram_var = tk.StringVar(value="VRAM: --")
        self.vram_detail_var = tk.StringVar(value="VRAM MB: --")

        self.status_var = tk.StringVar(value="Connecting...")

        title = tk.Label(
            self,
            text="Server Monitor",
            font=("Arial", 12, "bold")
        )
        title.pack(anchor="w", padx=5, pady=(5, 10))

        tk.Label(
            self,
            textvariable=self.cpu_var
        ).pack(anchor="w", padx=10)

        tk.Label(
            self,
            textvariable=self.ram_var
        ).pack(anchor="w", padx=10)

        tk.Label(
            self,
            textvariable=self.gpu_var
        ).pack(anchor="w", padx=10)

        tk.Label(
            self,
            textvariable=self.vram_var
        ).pack(anchor="w", padx=10)

        tk.Label(
            self,
            textvariable=self.status_var,
            fg="green"
        ).pack(anchor="w", padx=10, pady=(5, 5))

        tk.Label(
            self,
            text="Containers",
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=5, pady=(10, 2))
        tk.Label(
            self,
            textvariable=self.vram_detail_var
        ).pack(anchor="w", padx=10)
        self.containers_text = tk.Text(
            self,
            height=10,
            width=40
        )
        tk.Label(
            self,
            textvariable=self.cpu_var
            ).pack(anchor="w", padx=10)

        tk.Label(
            self,
            textvariable=self.cpu_status_var
        ).pack(anchor="w", padx=20)

        self.containers_text.pack(
            fill="both",
            expand=True,
            padx=5,
            pady=5
        )

        self.start_polling()

    def start_polling(self):
        self._poll()

    def stop(self):
        self.running = False

    def _poll(self):

        if not self.running:
            return

        def worker():

            try:

                response = requests.get(
                    SERVER_STATS_URL,
                    timeout=3
                )

                data = response.json()

                self.after(
                    0,
                    lambda: self.update_ui(data)
                )

            except Exception as ex:

                error_text = f"Connection error: {str(ex)}"

                self.after(
                    0,
                    lambda: self.status_var.set(
                        error_text
                    )
                )

            if self.running:
                self.after(
                    2000,
                    self._poll
                )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    def update_ui(self, data):

        self.cpu_var.set(
            f"CPU: {data.get('cpu_percent', 0)}%"
        )

        self.ram_var.set(
            f"RAM: {data.get('ram_percent', 0)}%"
        )

        gpu = data.get("gpu", {})

        gpu_percent = gpu.get(
            "gpu_percent",
            0
        )

        gpu_mem_percent = gpu.get(
            "gpu_memory_percent",
            0
        )

        gpu_mem_used = gpu.get(
            "gpu_memory_used_mb",
            0
        )

        gpu_mem_total = gpu.get(
            "gpu_memory_total_mb",
            0
        )

        self.gpu_var.set(
            f"GPU Usage: {gpu_percent}%"
        )

        self.vram_var.set(
            f"VRAM Usage: {gpu_mem_percent:.1f}%"
        )

        self.vram_detail_var.set(
            f"VRAM: {gpu_mem_used:.0f} / {gpu_mem_total:.0f} MB"
        )
        if gpu_percent > 50:
            self.status_var.set("🟠 Generating")
        elif gpu_percent > 0:
            self.status_var.set("🟡 Active")
        else:
            self.status_var.set("🟢 Idle")

        self.containers_text.delete(
            "1.0",
            tk.END
            )
        cpu_percent = data.get(
            "cpu_percent",
            0
            )

        self.cpu_var.set(
            f"CPU: {cpu_percent}%"
        )

        if cpu_percent >= 90:
            self.cpu_status_var.set(
                "🔴 Melting"
            )
        elif cpu_percent >= 60:
            self.cpu_status_var.set(
                "🟠 Working"
            )
        elif cpu_percent >= 20:
            self.cpu_status_var.set(
                "🟡 Active"
            )
        else:
            self.cpu_status_var.set(
                "🟢 Cool"
            )

        for container in data.get(
            "containers",
            []
        ):

            name = container.get(
                "name",
                "unknown"
            )

            mem = container.get(
                "memory_mb",
                0
            )

            status = container.get(
                "status",
                "?"
            )

            self.containers_text.insert(
                tk.END,
                f"{name}\n"
                f"   Status: {status}\n"
                f"   RAM: {mem:.0f} MB\n\n"
            )