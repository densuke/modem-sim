# Implementation Plan: Auto-Open Browser

- [x] 1. アプリケーション起動時のライフサイクルイベントを処理する
  - `main.py`に必要なモジュール（`os`, `webbrowser`, `contextlib`の`asynccontextmanager`）をインポートします。
  - `lifespan`という名前の非同期コンテキストマネージャ関数を定義します。
  - _Requirements: 1.1, 1.2, 2.1, 2.2_

- [x] 2. ブラウザを自動起動するロジックを実装する
  - `lifespan`関数内で、`AUTO_OPEN_BROWSER`環境変数の値を確認します。
  - 環境変数が`'false'`でない場合に限り、`webbrowser.open("http://127.0.0.1:8000")`を呼び出す処理を実装します。
  - _Requirements: 1.1, 1.2, 2.1, 2.2_

- [x] 3. ライフサイクルイベントハンドラをFastAPIアプリケーションに統合する
  - `main.py`内のFastAPIインスタンスの作成部分を、`app = FastAPI()`から`app = FastAPI(lifespan=lifespan)`へと変更し、作成した`lifespan`ハンドラを登録します。
  - _Requirements: 1.1, 1.2, 2.1, 2.2_