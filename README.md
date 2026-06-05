# SDR Signal Processing Analysis

Academic project on Software Defined Radio (SDR), digital signal processing, and signal quality evaluation using Python-based simulation artifacts.

## Project Summary
This project studies SDR concepts and demonstrates signal processing workflows through two practical artifacts:
- an FM-related signal quality simulation using low-pass filtering and SNR analysis
- a spectrum analyzer script that performs FFT-based frequency detection on synthetic signals

## Included Artifacts
- Final report in `report/final-report.pdf`
- Python source files in `src/`
- Raw CSV outputs in `results/raw-data/`
- Supporting notes in `docs/`

## Main Components
### 1. FM Signal Simulation
`src/fm_simulation.py` evaluates signal quality under multiple input SNR levels. The script:
- loads an input audio signal
- injects Gaussian noise at different SNR levels
- applies a low-pass filter
- measures output SNR and processing time
- exports results for comparison

### 2. Spectrum Analyzer
`src/spectrum_analyzer.py` synthesizes multiple frequency components, applies FFT analysis, and detects major spectral peaks. The script exports both full FFT output and a concise peak summary.

## Repository Structure
```text
.
|-- README.md
|-- report/
|   `-- final-report.pdf
|-- src/
|   |-- fm_simulation.py
|   `-- spectrum_analyzer.py
|-- results/
|   `-- raw-data/
|-- images/
`-- docs/
```

## Result Highlights
- SNR evaluation results are preserved in `results/raw-data/snr_results.csv`
- FFT frequency detection output is preserved in `results/raw-data/fft_results.csv`
- Peak detection summary is preserved in `results/raw-data/fft_peak_summary.csv`

## Technologies
Python, NumPy, SciPy, Pandas, Matplotlib, digital signal processing, SDR concepts

## Notes
This repository packages the available implementation artifacts and generated outputs from the SDR coursework project. Additional plots, input samples, or GNU Radio flowgraphs can be added later if available.
