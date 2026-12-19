import time

def main():
    durasi = 5.0
    t_mulai = time.monotonic()
    hitungan = 0
    blok = []

    while time.monotonic() - t_mulai < durasi:
        # Komputasi CPU berulang
        for _ in range(10000):
            hitungan += 1

        # Alokasi memori bertahap agar batas memori (mis. 128m) dapat teruji
        if len(blok) < 600:
            blok.append(bytearray(1024 * 1024))

    print(f"selesai: hitungan={hitungan}, blok_mb={len(blok)}", flush=True)

if __name__ == "__main__":
    main()
