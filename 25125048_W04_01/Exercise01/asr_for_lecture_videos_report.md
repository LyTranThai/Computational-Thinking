# Report: Automatic Speech Recognition (ASR) for Lecture Videos

**Assumptions & Context:**

* **Audio Profile:** Relatively clear speech, constant/predictable noise, mostly single-speaker (rare overlaps).
* **Language:** Consistent throughout the video (English or Vietnamese).
* **Processing Mode:** Online (streaming/chunked) or Offline (whole file).
* **Hardware Restrictions:** RTX 3060 12GB VRAM / Free Google Colab (T4 15GB) / Free Kaggle (P100/T4 16GB).
* **Objective:** Prioritize Accuracy and Speed. Fine-tuning is a fallback, not a primary preference.

## 1. Data set (Name, size, accessibility)

If fine-tuning or evaluation is required, the following datasets represent the best publicly available options for lecture-style or clear continuous speech. These are also the primary benchmarks used to evaluate the models below.

### English Datasets & Benchmarks
| Name | Repository / Source | Size (Hours) | Accessibility | Description | 
| ----- | ----- | ----- | ----- | ----- | 
| **TED-LIUM (v3)** | [AntoinePinault/TED-LIUM-v3](https://github.com/AntoinePinault/TED-LIUM-v3) | \~452 hrs | Free, Open | Extracted from TED talks. **Most representative benchmark for lecture scenarios**, single speaker, clear audio. | 
| **LibriSpeech** | [festvox/datasets-librispeech](https://github.com/festvox/datasets-librispeech) ([OpenSLR SLR12](https://www.openslr.org/12/)) | 1,000 hrs | Free, Open | Read English speech. Excellent baseline benchmark for quiet environments (LibriSpeech Clean). | 
| **Common Voice** | [common-voice/common-voice](https://github.com/common-voice/common-voice) | Thousands | Free, Open | Mozilla's multilingual dataset, heavily used in Hugging Face Open ASR leaderboards. |

### Vietnamese Datasets & Benchmarks
| Name | Repository / Source | Size (Hours) | Accessibility | Description | 
| ----- | ----- | ----- | ----- | ----- | 
| **Bud500** | [quocviet1998/Bud500](https://github.com/quocviet1998/Bud500) | 500 hrs | Free, Open | Open-source, diverse Vietnamese speech. Highly robust for training. | 
| **VLSP 2020** | [undertheseanlp/vlsp2020](https://github.com/undertheseanlp/vlsp2020) ([VLSP Official](https://vlsp.org.vn/vlsp2020/eval/asr)) | \~100-200 hrs | Registration required | Broadcast news/formal speech. **Most representative benchmark for real-world Vietnamese lectures.** | 
| **VIVOS** | [AILab-VNUHCM/vivos](https://github.com/AILab-VNUHCM/vivos) | 15 hrs | Free, Open | Foundational benchmark for Vietnamese ASR, recorded in studio environments. | 

## 2. Model & Benchmark Statistics

Given the constraints (free, accessible, 12GB VRAM limit), here are the most viable models, including the data they were trained and tested on:

1. **Faster-Whisper (OpenAI's Whisper via CTranslate2)** — GitHub: [SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper) (Base: [openai/whisper](https://github.com/openai/whisper))
   * **Training Data:** 680,000 hours of multilingual web audio.
   * **Benchmarks:** Dominates the Hugging Face Open ASR Leaderboard and Artificial Analysis (AA-WER) Index. On the FLEURS benchmark, standard Whisper Large scores \~10.7% Word Error Rate (WER) for Vietnamese.
   * **Suitability:** Exceptional zero-shot accuracy. The `large-v3` or `large-v3-turbo` models fit easily into 12GB VRAM for inference using INT8 quantization.

2. **PhoWhisper (VinAI)** — GitHub: [VinAIResearch/PhoWhisper](https://github.com/VinAIResearch/PhoWhisper)
   * **Training Data:** Fine-tuned specifically from the base Whisper architecture using an 844-hour proprietary dataset encompassing diverse Vietnamese accents.
   * **Benchmarks:** Achieves **6.33% WER on VIVOS** (Small model) and **15.93% WER on VLSP 2020 Task 1** (Small model), heavily outperforming base Whisper in Vietnamese.
   * **Suitability:** The top choice for Vietnamese offline processing. Available in sizes up to `large`, but `small` and `base` offer incredible speed.

3. **Vosk / Kaldi** — GitHub: [alphacep/vosk-api](https://github.com/alphacep/vosk-api) / [kaldi-asr/kaldi](https://github.com/kaldi-asr/kaldi)
   * **Training Data:** Trained on various open-source datasets (like LibriSpeech and Common Voice) depending on the specific language model downloaded.
   * **Suitability:** The absolute best for **Online/Streaming** processing on low resources. Memory usage is negligible (\~500MB). However, accuracy is lower than Whisper, especially on complex lecture vocabulary.

4. **NVIDIA Canary-Qwen (Alternative mention for English)** — GitHub: [NVIDIA/NeMo](https://github.com/NVIDIA/NeMo) (Model: [nvidia/canary-1b](https://huggingface.co/nvidia/canary-1b))
   * **Training Data:** 234,000 hours of English speech.
   * **Benchmarks:** Averages 5.63% WER on the Open ASR Leaderboard and an impressive 1.6% WER on LibriSpeech Clean. Highly accurate, though Whisper ecosystem tools (Faster-Whisper) are generally easier to deploy on consumer hardware.

## 3. Evaluation

### Comparison Categories

#### A. English vs. Vietnamese
* **English:** Faster-Whisper (`large-v3-turbo`) achieves state-of-the-art accuracy with no fine-tuning. Vocabulary coverage for academic lectures (measured against TED-LIUM) is near perfect.
* **Vietnamese:** Base Whisper struggles slightly with regional accents. PhoWhisper provides a massive accuracy boost (proven by VLSP scores) without needing custom fine-tuning.

#### B. Online vs. Offline
* **Offline (Whole file):** Faster-Whisper dominates. With 12GB VRAM, it can transcribe a 1-hour lecture in \~3-5 minutes.
* **Online (Streaming/Chunked):** Whisper's seq2seq architecture struggles with real-time streaming. Vosk is the winner here for true streaming, though you can use chunked Faster-Whisper with VAD for near-real-time processing with a 2-3 second delay.

#### C. Finetuning vs. No Finetuning (Zero-shot)
* **No Finetuning:** Highly recommended. Models trained on hundreds of thousands of hours (like Whisper) have $>90\%$ zero-shot accuracy for clear lecture speech.
* **Finetuning:** Only recommended if the lecture contains highly specific technical jargon not recognized by the base model.

### Hardware Limitations & Estimated Training Time
* **Hardware:** RTX 3060 12GB / Colab T4 15GB.
* **Inference (No FT):** All models fit easily. Faster-Whisper `large-v3` requires \~3.5GB VRAM (INT8).
* **Fine-Tuning:** Full fine-tuning of Whisper Large on 12GB VRAM is impossible. You must use **LoRA (PEFT) and 8-bit quantization**. Fine-tuning Whisper `small` or `base` on \~10 hours of custom data takes approximately **3 to 5 hours**.

## Leaderboard & Ranking

**Weighting Scheme:**
* **Accuracy:** 0.45 (Based on benchmark WER metrics like TED-LIUM and VLSP)
* **Speed:** 0.40 (Crucial for long lecture videos)
* **Memory Efficiency:** 0.15 (Important for 12GB VRAM)

*Points are awarded from 1 (Poor) to 5 (Excellent).*
*Formula:* $Score = (Accuracy \times 0.45) + (Speed \times 0.40) + (Memory \times 0.15)$

### Scenario 1: English Offline (No Finetuning)
| Model | Acc (1-5) | Speed (1-5) | Mem (1-5) | Weighted Score | 
| ----- | ----- | ----- | ----- | ----- | 
| **Faster-Whisper (large-v3-turbo)** | 5 | 4 | 3 | **4.30** | 
| Standard Whisper (large-v3) | 5 | 2 | 2 | 3.35 | 
| Vosk (English) | 3 | 5 | 5 | 4.10 | 

### Scenario 2: Vietnamese Offline (No Finetuning)
| Model | Acc (1-5) | Speed (1-5) | Mem (1-5) | Weighted Score | 
| ----- | ----- | ----- | ----- | ----- | 
| **PhoWhisper (large)** | 5 | 3 | 2 | **3.75** | 
| **Faster-Whisper (large-v3)** | 4 | 4 | 3 | **3.85** | 
| PhoWhisper (small) | 3.5 | 5 | 5 | **4.325** *(Highest score due to extreme speed and memory efficiency with solid accuracy)* | 

### Scenario 3: Online (Streaming/Chunked Fetching)
| Model | Acc (1-5) | Speed (1-5) | Mem (1-5) | Weighted Score | 
| ----- | ----- | ----- | ----- | ----- | 
| **Vosk** | 3.5 | 5 | 5 | **4.325** | 
| Faster-Whisper (with VAD chunks) | 4.5 | 3 | 3 | 3.675 | 

## 4. Conclusion

For **Automatic Speech Recognition on lecture videos**, relying on strong zero-shot models heavily outweighs the resource cost of fine-tuning given your RTX 3060 12GB constraint. 

**Final Recommendations:**
1. **For English Offline:** Use **Faster-Whisper (`large-v3-turbo`)**. Its training on 680,000 hours of data makes it exceptionally accurate for TED-LIUM-style lecture audio.
2. **For Vietnamese Offline:** Use **PhoWhisper (`small` or `large`)**. Its specific fine-tuning on 844 hours of Vietnamese audio gives it proven superiority on benchmarks like VLSP 2020 over base Whisper models.
3. **For Online/Streaming:** Use **Vosk** for immediate word-by-word streaming, or chunked Faster-Whisper if you need high accuracy and can tolerate slight delays. 
4. **Fine-Tuning Strategy:** Avoid unless absolutely necessary for niche technical jargon. If required, limit it to LoRA fine-tuning on smaller models (like PhoWhisper Small) to respect the 12GB VRAM limit.