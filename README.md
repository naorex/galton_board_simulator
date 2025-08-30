# Galton Board Simulator

PythonとPygameで作成されたインタラクティブなガルトンボードシミュレーターです。ボールが釘の三角形の配列を通過する様子をシミュレートし、二項分布を可視化することで中心極限定理を表現します。

ユーザーはピンの段数やボールの総数を自由に変更し、それらのパラメータが最終的な分布にどのように影響するかを確認できます。

## 起動イメージ

<img src="image.png" width="400">

## 主な機能

- **インタラクティブなGUI:** シミュレーションのパラメータを設定画面で調整可能
- **リアルタイムアニメーション:** ボールが落下し、ピンに衝突する様子を可視化
- **動的ヒストグラム:** ビンに溜まったボールの分布をリアルタイムで更新
- **調整可能なパラメータ:**
  - ピンの段数
  - ボールの総数
- **コンテナ化:** `Dockerfile`を同梱しており、一貫した環境で簡単にセットアップ・実行が可能

## 技術スタック

- Python 3.13
- Pygame
- uv
- Docker

## ローカルでの実行方法

1.  **リポジトリをクローン:**

    ```bash
    git clone <repository-url>
    cd galton_board_simulator
    ```

2.  **仮想環境の作成と有効化:**
    `uv`を使用して仮想環境を作成します。

    ```bash
    uv venv
    ```

    **Windows:**

    ```bash
    .venv\Scripts\activate
    ```

    **macOS/Linux:**

    ```bash
    source .venv/bin/activate
    ```

3.  **依存関係のインストール:**
    `uv`を使って`requirements.txt`から必要なパッケージをインストールします。

    ```bash
    uv pip install -r requirements.txt
    ```

4.  **アプリケーションの実行:**
    ```bash
    python galton_board.py
    ```
    設定ウィンドウが開き、シミュレーションを開始できます。

## Dockerでの実行方法

同梱の`Dockerfile`を使用して、コンテナ化された環境でシミュレーターをビルド・実行できます。

1.  **Dockerイメージのビルド:**
    プロジェクトのルートディレクトリで以下のコマンドを実行します。

    ```bash
    docker build -t galton-board-simulator .
    ```

2.  **Dockerコンテナの実行:**
    DockerコンテナからGUIアプリケーションを実行するには、ホストマシンのディスプレイに接続するための設定が必要です。コマンドはOSによって異なります。

    **前提条件:**
    ホストマシン上でXサーバーが実行されている必要があります。
    - **Windows:** [VcXsrv](https://sourceforge.net/projects/vcxsrv/) や [X410](https://x410.dev/) などのXサーバーをインストールして起動します。
    - **macOS:** [XQuartz](https://www.xquartz.org/) をインストールして起動します。
    - **Linux:** 通常、デフォルトでXサーバーが実行されています。

    ***

    #### **実行コマンド:**
    - **Windows (VcXsrvを使用する場合):**
      1. VcXsrvを起動します。起動オプションで**"Disable access control"**にチェックを入れてください。
      2. 以下のコマンドを実行します。

      ```bash
      docker run -it --rm -e DISPLAY=host.docker.internal:0 galton-board-simulator
      ```

    - **macOS (XQuartzを使用する場合):**
      1. XQuartzを起動し、設定の「セキュリティ」タブで「ネットワークからの接続を許可」を有効にします。
      2. ターミナルで `xhost + 127.0.0.1` を実行します。
      3. 以下のコマンドを実行します。

      ```bash
      docker run -it --rm -e DISPLAY=host.docker.internal:0 galton-board-simulator
      ```

    - **Linux:**
      ```bash
      xhost +local:docker
      docker run -it --rm --net=host -e DISPLAY=$DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix galton-board-simulator
      ```
