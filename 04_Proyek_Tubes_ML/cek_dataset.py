import os
import pandas as pd


def main():
    # 1. Memuat Dataset file CSV
    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(
        base_dir,
        "Dataset",
        "indonesia_kesehatan_mental_gen_z_akademik_enriched_2026_2.csv",
    )

    df = pd.read_csv(csv_path, sep=None, engine="python")

    print("=" * 60)
    print("1. DATASET FILE CSV")
    print("=" * 60)
    print(f"Nama File : {os.path.basename(csv_path)}")

    # 2. Periksa Jumlah Kolom, Jumlah Baris, dan Missing Value
    print("\n" + "=" * 60)
    print("2. PEMERIKSAAN STRUKTUR & MISSING VALUE")
    print("=" * 60)
    jumlah_baris, jumlah_kolom = df.shape
    print(f"Jumlah Baris (Row)    : {jumlah_baris:,}")
    print(f"Jumlah Kolom (Column) : {jumlah_kolom}")

    missing_per_col = df.isnull().sum()
    total_missing = int(missing_per_col.sum())
    print(f"Total Missing Value   : {total_missing}")
    if total_missing > 0:
        print("Detail Missing Value per Kolom:")
        print(missing_per_col[missing_per_col > 0])
    else:
        print("Status Data Kosong    : Bersih (0 missing value di semua kolom)")

    # 3. Keseimbangan Kelas Target
    print("\n" + "=" * 60)
    print("3. KESEIMBANGAN KELAS TARGET")
    print("=" * 60)
    target_col = "kategori_keparahan_depresi_kecemasan"
    if target_col in df.columns:
        counts = df[target_col].value_counts()
        percentages = df[target_col].value_counts(normalize=True) * 100
        ringkasan = pd.DataFrame({
            "Jumlah": counts,
            "Persentase (%)": percentages.round(2),
        })
        print(f"Kolom Target: {target_col}\n")
        print(ringkasan.to_string())
    else:
        print(f"Kolom '{target_col}' tidak ditemukan.")


if __name__ == "__main__":
    main()
