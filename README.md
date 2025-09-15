# mp3-scribe

フォルダ内の MP3 音声ファイルを一括で書き起こし、テキストファイルとして保存する Python スクリプトです。  
バックエンドとして [whisper.cpp](https://github.com/ggerganov/whisper.cpp) を利用します。

---

## 環境

- Machine: **Mac mini (Apple M4, 16GB RAM, 512GB SSD)**
- OS: macOS (2025 時点)
- whisper.cpp: ビルド済み (`whisper-cli` 使用)
- モデル: `ggml-large-v3-q5_0.bin`（量子化済み large モデル）
- Python: pyenv 経由

---

## フォルダ構成

```
mp3-scribe/
├── work    # MP3 音源を入れる
├── text    # 書き起こし結果 (.txt) が出力される
└── transcribe_mp3s.py
```

---

## セットアップ手順

1. whisper.cpp をビルド  
   ```bash
   cd ~/whisper.cpp
   make
   ```

2. モデルをダウンロード  
   ```bash
   ./models/download-ggml-model.sh large-v3
   # 必要なら量子化して q5_0 版を利用可能
   ```

3. プロジェクトフォルダ作成  
   ```bash
   mkdir -p ~/Desktop/mp3-scribe/{work,text}
   cp transcribe_mp3s.py ~/Desktop/mp3-scribe/
   ```

---

## 実行方法

1. `work` フォルダに MP3 ファイルを置く  
2. 下記コマンドを実行  
   ```bash
   cd ~/Desktop/mp3-scribe
   python3 transcribe_mp3s.py
   ```
3. 書き起こし結果が `text/<ファイル名>.txt` として保存される

---

## 実装のポイント

- **mp3 を直接入力可能**  
  whisper-cli は mp3/ogg/flac/wav に対応しているため、  
  ffmpeg を経由せず mp3 を直接処理します。

- **ffmpeg について**  
  一部のバージョンや他環境では mp3 が直接読めないことがあります。  
  その場合は ffmpeg を利用して WAV (16kHz mono PCM) に変換してください:  
  ```bash
  ffmpeg -y -i input.mp3 -ar 16000 -ac 1 -c:a pcm_s16le output.wav
  ```
  変換後は `-f output.wav` を whisper-cli に渡します。

- **`--task` オプションは不要**  
  whisper-cli はデフォルトで transcribe（翻訳なし）。  
  翻訳したい場合のみ `-tr/--translate` を使います。

- **エラーハンドリング**  
  - 失敗したファイルはスキップして続行  
  - 最後に失敗一覧を表示  

---

## 引っかかったポイント

- 初期は `main` 実行ファイルが見当たらず → `make` で `whisper-cli` をビルド  
- mp3 が直接処理できるか不明 → 実機 `-h` 確認で対応を確認  
- `--task transcribe` がエラー → 削除して正常動作  
- 複数ファイル処理に対応 → `work` 内の全 mp3 をループ処理  

---

## 今後の拡張

- SRT/VTT 出力 (`-osrt -ovtt`) による字幕化  
- VAD（Voice Activity Detection）有効化で長尺音声の安定処理  
- 並列処理による複数ファイル同時処理  

---

## ライセンス

このスクリプトは MIT ライセンスです。  
whisper.cpp は [ggerganov/whisper.cpp](https://github.com/ggerganov/whisper.cpp) に従います。
