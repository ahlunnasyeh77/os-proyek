import argparse
import csv
import json
import os
import statistics
import subprocess
import time
import urllib.request

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL = "qwen2.5:0.5b"
PROMPT = "Jelaskan secara singkat perbedaan proses dan thread dalam satu paragraf."


def baca_proc_status():
    pgfault = 0
    pgmajfault = 0
    vol_cs = 0
    nonvol_cs = 0
    rss_kb = 0

    try:
        with open("/proc/self/stat", "r", encoding="utf-8") as f:
            # Format: pid (comm) state ppid ... minflt(10) cminflt(11) majflt(12) cmajflt(13)
            raw = f.read()
            rparen = raw.rfind(")")
            fields = raw[rparen + 2 :].split()
            # fields[0] = state (field 3 in /proc/pid/stat)
            # minflt is field 10 -> index 7; majflt is field 12 -> index 9
            if len(fields) > 9:
                pgfault = int(fields[7])
                pgmajfault = int(fields[9])
    except OSError:
        pass

    try:
        with open("/proc/self/status", "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith("voluntary_ctxt_switches:"):
                    vol_cs = int(line.split(":")[1].strip())
                elif line.startswith("nonvoluntary_ctxt_switches:"):
                    nonvol_cs = int(line.split(":")[1].strip())
                elif line.startswith("VmRSS:"):
                    rss_kb = int(line.split()[1].strip())
    except OSError:
        pass

    return pgfault, pgmajfault, vol_cs + nonvol_cs, rss_kb / 1024.0


def cek_memori_container(nama="so-ollama"):
    try:
        out = subprocess.check_output(
            ["docker", "stats", nama, "--no-stream", "--format", "{{.MemUsage}}"],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        # Contoh: "630.5MiB / 7.64GiB"
        bagian_kiri = out.split("/")[0].strip()
        if bagian_kiri.endswith("GiB"):
            return float(bagian_kiri[:-3]) * 1024.0
        if bagian_kiri.endswith("MiB"):
            return float(bagian_kiri[:-3])
        if bagian_kiri.endswith("KiB"):
            return float(bagian_kiri[:-3]) / 1024.0
        if bagian_kiri.endswith("B"):
            return float(bagian_kiri[:-1]) / (1024.0 * 1024.0)
    except Exception:
        pass
    return None


def satu_kali_ukur(keep_alive):
    f0, maj0, cs0, rss0 = baca_proc_status()
    payload = {
        "model": MODEL,
        "prompt": PROMPT,
        "stream": False,
        "keep_alive": keep_alive,
    }
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        OLLAMA_URL,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=120) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    elapsed = time.perf_counter() - t0

    f1, maj1, cs1, rss1 = baca_proc_status()

    load_ns = body.get("load_duration", 0)
    muat_detik = load_ns / 1e9 if load_ns else elapsed

    eval_count = body.get("eval_count", 0)
    eval_ns = body.get("eval_duration", 0)
    token_per_detik = (eval_count / (eval_ns / 1e9)) if eval_ns > 0 else 0.0

    mem_container = cek_memori_container("so-ollama")
    memori_mb = mem_container if mem_container is not None else max(rss0, rss1)

    return {
        "muat_detik": round(muat_detik, 4),
        "token_per_detik": round(token_per_detik, 2),
        "pgfault": max(0, f1 - f0),
        "pgmajfault": max(0, maj1 - maj0),
        "context_switch": max(0, cs1 - cs0),
        "memori_mb": round(memori_mb, 2),
    }


def main():
    parser = argparse.ArgumentParser(description="Ukur performa model Ollama")
    parser.add_argument("--label", required=True, help="Label percobaan")
    parser.add_argument("--muat-ulang", action="store_true", help="Paksa muat ulang model")
    parser.add_argument("--ulang", type=int, default=3, help="Jumlah pengulangan (default: 3)")
    parser.add_argument("--keluaran", default="hasil.csv", help="Nama berkas CSV keluaran")
    args = parser.parse_args()

    keep_alive = 0 if args.muat_ulang else "5m"
    sampel = [satu_kali_ukur(keep_alive) for _ in range(max(1, args.ulang))]

    kolom_metrik = [
        "muat_detik",
        "token_per_detik",
        "pgfault",
        "pgmajfault",
        "context_switch",
        "memori_mb",
    ]
    ringkasan = {"label": args.label}
    for k in kolom_metrik:
        ringkasan[k] = round(statistics.median(item[k] for item in sampel), 4)

    fieldnames = ["label"] + kolom_metrik
    file_ada = os.path.exists(args.keluaran)

    with open(args.keluaran, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_ada:
            writer.writeheader()
        writer.writerow(ringkasan)

    print(json.dumps(ringkasan, indent=2))


if __name__ == "__main__":
    main()
