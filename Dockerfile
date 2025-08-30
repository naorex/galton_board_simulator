# Python 3.13の公式イメージをベースにする
FROM python:3.13-slim

# uvをインストール
RUN pip install uv

# Pygameの実行に必要なOSライブラリをインストール
RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# 作業ディレクトリを設定
WORKDIR /app

# requirements.txtをコピーして、uvで依存関係をインストール
COPY requirements.txt .
RUN uv pip install --system --no-cache -r requirements.txt

# アプリケーションコードをコピー
COPY galton_board.py .

# X11フォワーディングのための環境変数を設定
# ホストのXサーバーに接続するために必要
ENV DISPLAY=:0

# コンテナ起動時にアプリケーションを実行
CMD ["python", "galton_board.py"]
