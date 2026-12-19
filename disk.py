def hitung(urutan, awal):
    total, pos = 0, awal
    for x in urutan:
        total += abs(x - pos)
        pos = x
    return total

def fcfs(q, h):
    return q[:]

def sstf(q, h):
    sisa, urut, pos = q[:], [], h
    while sisa:
        t = min(sisa, key=lambda x: abs(x - pos))
        urut.append(t)
        sisa.remove(t)
        pos = t
    return urut

def scan(q, h, maks=199):
    atas = sorted(x for x in q if x >= h)
    bawah = sorted((x for x in q if x < h), reverse=True)
    return atas + [maks] + bawah

def cscan(q, h, maks=199):
    atas = sorted(x for x in q if x >= h)
    bawah = sorted(x for x in q if x < h)
    return atas + [maks, 0] + bawah

if __name__ == "__main__":
    workloads = [
        ("Workload 1 (0..199, arah naik, awal=50)", [82, 170, 43, 140, 24, 16, 190], 50),
        ("Workload 2 (0..199, arah naik, awal=100)", [90, 95, 100, 105, 110, 92, 108], 100),
    ]
    for nama_w, q, h in workloads:
        print(f"=== {nama_w} ===")
        for nama, fn in (("FCFS", fcfs), ("SSTF", sstf), ("SCAN", scan), ("C-SCAN", cscan)):
            u = fn(q, h)
            print(f"{nama:6s} total = {hitung(u, h):3d} urutan = {u}")
