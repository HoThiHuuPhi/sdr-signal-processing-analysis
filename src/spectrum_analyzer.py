from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

np.random.seed(42)

OUTPUT_DIR = Path('.')
FS = 2.4e6
N = 1024
FREQS_INPUT = [100e3, 200e3, 500e3]
NOISE_STD = 0.3


def find_local_peaks(magnitude: np.ndarray, freq_axis: np.ndarray):
    peaks = []
    for i in range(1, len(magnitude) - 1):
        if magnitude[i] > magnitude[i - 1] and magnitude[i] > magnitude[i + 1]:
            peaks.append((freq_axis[i], magnitude[i]))
    return peaks


def main():
    t = np.arange(N) / FS
    signal = sum(np.sin(2 * np.pi * f * t) for f in FREQS_INPUT)
    noise = NOISE_STD * np.random.randn(N)
    signal_noisy = signal + noise

    window = np.hanning(N)
    fft_result = np.fft.fft(signal_noisy * window)
    fft_mag = 20 * np.log10(np.abs(fft_result[: N // 2]) / N + 1e-12)
    freq_axis = np.fft.fftfreq(N, 1 / FS)[: N // 2]
    freq_khz = freq_axis / 1e3

    df = pd.DataFrame({'Frequency_kHz': freq_khz, 'Magnitude_dB': fft_mag})
    df.to_csv(OUTPUT_DIR / 'fft_results.csv', index=False)

    peaks = find_local_peaks(fft_mag, freq_khz)
    peaks = sorted(peaks, key=lambda x: x[1], reverse=True)

    expected_khz = sorted([f / 1e3 for f in FREQS_INPUT])
    selected_peaks = []
    used_indices = set()
    for expected in expected_khz:
        candidates = [
            (idx, p[0], p[1], abs(p[0] - expected))
            for idx, p in enumerate(peaks)
            if idx not in used_indices
        ]
        best = min(candidates, key=lambda x: x[3])
        used_indices.add(best[0])
        selected_peaks.append(best)

    peak_rows = []
    for expected, (_, detected_freq, detected_mag, err) in zip(expected_khz, selected_peaks):
        peak_rows.append(
            {
                'Expected_Frequency_kHz': round(expected, 3),
                'Detected_Frequency_kHz': round(float(detected_freq), 3),
                'Frequency_Error_kHz': round(float(detected_freq - expected), 3),
                'Peak_Magnitude_dB': round(float(detected_mag), 3),
            }
        )

    peak_df = pd.DataFrame(peak_rows)
    peak_df.to_csv(OUTPUT_DIR / 'fft_peak_summary.csv', index=False)

    plt.figure(figsize=(11, 5))
    plt.plot(freq_khz, fft_mag, linewidth=0.9)
    for row in peak_rows:
        plt.axvline(row['Detected_Frequency_kHz'], linestyle='--', alpha=0.7)
        plt.text(
            row['Detected_Frequency_kHz'] + 5,
            row['Peak_Magnitude_dB'] - 1,
            f"{row['Detected_Frequency_kHz']}",
        )
    plt.xlabel('Frequency (kHz)')
    plt.ylabel('Magnitude (dB)')
    plt.title('Spectrum Analyzer - FFT Output')
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'spectrum_plot.png', dpi=150)
    plt.close()


if __name__ == '__main__':
    main()
