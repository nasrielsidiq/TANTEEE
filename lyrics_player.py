import json
import time
import os

DEFAULT_LAST_DURATION = 3.0   # durasi baris terakhir (detik)
MIN_CHAR_DELAY = 0.01         # batas bawah jeda per karakter

# contoh delays: jeda tambahan setelah tiap baris (index sesuai urutan JSON)
delays = [0.01, 1.1, 1.5, 1.0, 1.0]

def parse_time_to_seconds(t: str) -> float:
    """Terima format mm:ss atau hh:mm:ss atau mm:ss.ms -> kembalikan detik (float)."""
    # dukung juga format "00:01.500"
    if "." in t.split(":")[-1]:
        # ada millisecond bagian
        parts = t.split(":")
        parts = [float(p) for p in parts]
    else:
        parts = [float(p) for p in t.split(":")]
    if len(parts) == 2:
        minutes, seconds = parts
        return minutes * 60 + seconds
    elif len(parts) == 3:
        hours, minutes, seconds = parts
        return hours * 3600 + minutes * 60 + seconds
    else:
        raise ValueError("Format waktu tak dikenali: " + t)

def load_lyrics(path: str):
    if not os.path.exists(path):
        raise FileNotFoundError(f"File '{path}' tidak ditemukan.")
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    # JANGAN SORT — gunakan urutan aslinya dari file JSON
    return data

def play_lyrics(path: str):
    lyrics = load_lyrics(path)
    if len(lyrics) == 0:
        print("Tidak ada lirik di file.")
        return

    # ambil waktu absolut (detik) untuk tiap baris sesuai urutan file
    times = [parse_time_to_seconds(l.get("time", "00:00")) for l in lyrics]
    # print("Waktu baris (detik):", times)
    # jadikan relatif terhadap baris pertama agar baris pertama tidak menunggu terlalu lama
    base = times[0]
    rel_times = [t - base for t in times]
    # print("log times", times)

    # durasi tiap baris = waktu (baris berikutnya) - waktu (baris sekarang) **berdasarkan urutan file**
    durations = []
    for i in range(len(times)):
        if i < len(times) - 0:
            dur = times[i]
            # jika dur negatif atau 0 (timestamp berikutnya lebih kecil), beri default minimal
            # print('data dur:', dur)
            if dur <= 0:
                dur = DEFAULT_LAST_DURATION
        else:
            dur = DEFAULT_LAST_DURATION
        durations.append(max(dur, 0.05))

    # print("🎵 Mulai pemutaran lirik (urut sesuai JSON)...\n")

    start_time = time.time()
    # print("⏱️  Waktu mulai:", start_time)
    # time.sleep(0.5)  # sedikit jeda sebelum mulai
    for idx, item in enumerate(lyrics):
        target = rel_times[idx]
        # tunggu sampai waktunya mulai baris ini (relatif terhadap start_time)
        while (time.time() - start_time) < target:
            time.sleep(0.005)

        # jika waktunya sudah lewat (karena timestamp lebih kecil dari waktu sekarang), jalankan langsung
        lyric_text = str(item.get("lyric", ""))

        duration = durations[idx]
        # print(f"[{lyric_text}] (durasi: {duration:.2f}s)")
        if len(lyric_text) == 0:
            print()  # kosong -> newline
        else:
            # hitung jeda per karakter agar finish kira2 pada akhir durasi
            per_char = max(duration / len(lyric_text), MIN_CHAR_DELAY)
            line_start = time.time()
            for ch in lyric_text:
                print(ch, end="", flush=True)
                time.sleep(per_char)
            print()
            elapsed = time.time() - line_start
            if elapsed < duration:
                time.sleep(duration - elapsed)

        # delay tambahan setelah tiap baris jika ada di list delays
        extra = delays[idx] if idx < len(delays) else 0
        if extra > 0:
            time.sleep(extra)

    # print("\n✅ Lirik selesai diputar!")

if __name__ == "__main__":
    play_lyrics("lyric.json")
