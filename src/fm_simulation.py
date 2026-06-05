import csv
import time
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

np.random.seed(42)

OUTPUT_DIR = Path('.')
AUDIO_PATH = Path('test.wav')
SNR_DB_LIST = [0, 5, 10, 15, 20, 25, 30]
LOWPASS_CUTOFF = 5000
FILTER_ORDER = 5

def load_signal(audio_path: Path):
    if not audio_path.exists():
        raise FileNotFoundError(f"Không tìm thấy file đầu vào: {audio_path}")

    sample_rate, audio_signal = wavfile.read(audio_path)
    audio_signal = audio_signal.astype(np.float32)

    if audio_signal.ndim > 1:
        audio_signal = audio_signal.mean(axis=1)

    audio_signal /= np.max(np.abs(audio_signal)) + 1e-12
    return sample_rate, audio_signal


def butter_lowpass(cutoff: float, fs: float, order: int = 5):
    nyq = 0.5 * fs
    normal_cutoff = cutoff / nyq
    b, a = butter(order, normal_cutoff, btype='low')
    return b, a


def calc_snr_db(reference: np.ndarray, estimate: np.ndarray) -> float:
    error = reference - estimate
    signal_power = np.mean(reference ** 2)
    error_power = np.mean(error ** 2) + 1e-12
    return 10 * np.log10(signal_power / error_power)


def main():
    fs, audio_signal = load_signal(AUDIO_PATH)
    b, a = butter_lowpass(LOWPASS_CUTOFF, fs, FILTER_ORDER)

    results = []
    signal_power = np.mean(audio_signal ** 2)

    for snr_db in SNR_DB_LIST:
        start = time.perf_counter()

        noise_power = signal_power / (10 ** (snr_db / 10))
        noise = np.sqrt(noise_power) * np.random.randn(len(audio_signal))
        received = audio_signal + noise
        filtered = lfilter(b, a, received)

        elapsed_ms = (time.perf_counter() - start) * 1000

        input_snr_measured = calc_snr_db(audio_signal, received)
        output_snr = calc_snr_db(audio_signal, filtered)

        results.append(
            {
                'SNR_input_target_dB': round(float(snr_db), 2),
                'SNR_input_measured_dB': round(float(input_snr_measured), 2),
                'SNR_output_dB': round(float(output_snr), 2),
                'Noise_Power': round(float(noise_power), 8),
                'Process_Time_ms': round(float(elapsed_ms), 3),
            }
        )

    csv_path = OUTPUT_DIR / 'snr_results.csv'
    with csv_path.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    snr_in = [r['SNR_input_measured_dB'] for r in results]
    snr_out = [r['SNR_output_dB'] for r in results]
    proc_time = [r['Process_Time_ms'] for r in results]

    plt.figure(figsize=(10, 4))

    plt.subplot(1, 2, 1)
    plt.plot(snr_in, snr_out, marker='o')
    plt.xlabel('Measured input SNR (dB)')
    plt.ylabel('Output SNR (dB)')
    plt.title('Input SNR vs Output SNR')
    plt.grid(True)

    plt.subplot(1, 2, 2)
    plt.bar(range(len(proc_time)), proc_time)
    plt.xticks(range(len(proc_time)), [str(x) for x in SNR_DB_LIST])
    plt.xlabel('Target input SNR (dB)')
    plt.ylabel('Time (ms)')
    plt.title('Processing time')
    plt.grid(True)

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'results.png', dpi=150)
    plt.close()


if __name__ == '__main__':
    main()