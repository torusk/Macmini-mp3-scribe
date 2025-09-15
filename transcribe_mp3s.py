#!/usr/bin/env python3
"""
transcribe_mp3s.py

フォルダ内の MP3 音源を一括で文字起こしするスクリプト。
バックエンドとして whisper.cpp の `whisper-cli` を利用します。

使い方:
  1. `work/` フォルダに mp3 を入れる
  2. `python3 transcribe_mp3s.py` を実行
  3. 書き起こし結果は `text/` に <元ファイル名>.txt として出力される

前提:
  - whisper.cpp がビルド済み
  - `whisper-cli` 実行ファイルのパスを正しく設定すること
  - モデル (例: ggml-large-v3-q5_0.bin) が存在すること
"""

from pathlib import Path
import subprocess
import os
import sys

# ---- 設定 ----
# whisper.cpp 実行ファイルのパス
# !!! 環境に合わせて "username" を実際のユーザ名に変更してください !!!
WHISPER_BIN = Path("/Users/username/whisper.cpp/build/bin/whisper-cli")

# 使用するモデルファイルのパス
# !!! 環境に合わせて "username" を実際のユーザ名に変更してください !!!
MODEL_PATH  = Path("/Users/username/whisper.cpp/models/ggml-large-v3-q5_0.bin")

# 言語設定: "auto" にすると自動判定（英語メイン + 一部日本語でもOK）
LANG        = "auto"

# スレッド数（CPUコア数に合わせる）
THREADS     = os.cpu_count() or 4
# --------------


def ensure_exists(path: Path, kind: str):
    """ファイルやディレクトリが存在するかチェック。なければ終了。"""
    if not path.exists():
        print(f"[ERROR] {kind} が見つかりません: {path}")
        sys.exit(1)


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    """サブプロセスを実行して結果を返す。失敗時は例外を投げる。"""
    return subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)


def main():
    # スクリプトの場所を基準に work/ と text/ を使う
    script_dir = Path(__file__).resolve().parent
    work_dir   = script_dir / "work"
    text_dir   = script_dir / "text"

    ensure_exists(WHISPER_BIN, "whisper 実行ファイル")
    ensure_exists(MODEL_PATH,  "モデルファイル")
    ensure_exists(work_dir,    "work ディレクトリ")
    text_dir.mkdir(exist_ok=True)

    # work ディレクトリ内の mp3 ファイルを収集
    mp3s = sorted(work_dir.glob("*.mp3"))
    if not mp3s:
        print("[INFO] work に .mp3 が見つかりません。ファイルを置いてから再実行してください。")
        return

    print(f"[INFO] 対象 {len(mp3s)} 件 / スレッド {THREADS} / 言語 {LANG}")

    failures = []
    for i, mp3 in enumerate(mp3s, 1):
        base     = mp3.stem
        out_base = text_dir / base           # -of 用（拡張子は付けない）
        out_txt  = text_dir / f"{base}.txt"

        print(f"\n[{i}/{len(mp3s)}] {mp3.name} → {out_txt.name}")

        # whisper-cli コマンドを組み立て
        wh_cmd = [
            str(WHISPER_BIN),
            "-m", str(MODEL_PATH),
            "-f", str(mp3),       # MP3 を直接入力可能
            "-t", str(THREADS),
            "-l", LANG,
            "-otxt",              # TXT 出力
            "-of", str(out_base), # 出力ベース（拡張子は不要）
        ]

        try:
            proc = run(wh_cmd)
        except subprocess.CalledProcessError as e:
            print("[ERROR] whisper-cli 実行に失敗しました。ログ：")
            print(e.stdout)
            failures.append(mp3.name)
            continue

        if out_txt.exists() and out_txt.stat().st_size > 0:
            print("[OK] 生成:", out_txt)
        else:
            print("[WARN] txt が生成されませんでした:", out_txt)
            failures.append(mp3.name)

    if failures:
        print("\n[RESULT] 完了（失敗あり）")
        for f in failures:
            print(" -", f)
        sys.exit(2)
    else:
        print("\n[RESULT] すべて成功")


if __name__ == "__main__":
    main()
