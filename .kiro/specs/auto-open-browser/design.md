# Technical Design: Auto-Open Browser

## Overview
**Purpose**: この機能は、開発サーバー起動時に自動でブラウザを開くことで、開発者の体験を向上させます。
**Users**: このアプリケーションの開発者。
**Impact**: `main.py`のアプリケーション起動ロジックを変更し、サーバー起動と同時にブラウザが立ち上がるようになります。

### Goals
- サーバー起動後、手動でブラウザを開く手間をなくす。
- 開発サイクルを高速化し、すぐにアプリケーションの動作確認ができるようにする。

### Non-Goals
- 本番環境での自動起動は対象外とする。
- 特定のブラウザを指定する機能は含めない（OSのデフォルトブラウザを使用する）。

## Architecture

### Existing Architecture Analysis
現在のシステムはFastAPIをWebフレームワークとして利用しています。`main.py`がアプリケーションのエントリーポイントであり、`uvicorn`によって起動されます。この設計では、FastAPIの提供するアプリケーションライフサイクルイベントを利用して、既存の構造にクリーンな形で新機能を追加します。

### Technology Stack and Design Decisions

**Key Design Decisions**:
- **Decision**: FastAPIの`lifespan`イベントハンドラ内で、Python標準ライブラリの`webbrowser`モジュールを使用する。
- **Context**: アプリケーションの起動が完了した直後という特定のタイミングで、クロスプラットフォームな方法でブラウザを起動する必要がある。
- **Alternatives**:
    1.  **`uvicorn`をラップするシェルスクリプトを作成**: サーバー起動コマンドが複雑になり、OS間の互換性を別途担保する必要があるため、管理が煩雑になる。
    2.  **フロントエンドのJavaScriptで検知**: サーバーが起動したことをフロントエンド側で確実に検知するのは困難であり、信頼性の低いアプローチとなる。
- **Selected Approach**: FastAPIの`lifespan`は、アプリケーションの起動・終了イベントを扱うための公式で推奨される方法です。`@asynccontextmanager`と組み合わせることで、起動時に一度だけ実行したい処理を簡潔かつ確実に記述できます。また、`webbrowser`モジュールはPythonの標準ライブラリであり、追加の依存関係なしにWindowsやmacOSといった主要なOSでデフォルトブラウザを起動できるため、最適です。
- **Rationale**: このアプローチは、既存のフレームワーク（FastAPI）に深く統合されており、外部ツールやスクリプトへの依存を増やさずに、シンプルかつ堅牢に要件を実現できます。
- **Trade-offs**: `webbrowser`モジュールはGUI環境でのみ動作するため、ヘッドレス環境（例: Dockerコンテナ内）で実行した場合は効果がありませんが、今回の要件（開発者のローカル環境）では問題になりません。

## System Flows

### Application Startup Flow
```mermaid
graph TD
    A[サーバー起動] --> B{AUTO_OPEN_BROWSER <br> 環境変数をチェック};
    B -->|"false"ではない、または未設定| C[webbrowser.open()を呼び出す];
    B -->|"false"である| D[何もしない];
    C --> E[アプリケーション利用可能];
    D --> E;
```

## Requirements Traceability
- **1.1, 1.2 (自動起動)**: `main.py`の`lifespan`コンテキストマネージャ内で`webbrowser.open()`を呼び出すことで実現。
- **2.1, 2.2 (無効化)**: `lifespan`内で`os.getenv("AUTO_OPEN_BROWSER")`をチェックし、処理を分岐させることで実現。

## Components and Interfaces

### `main.py`
**Responsibility**: アプリケーションのエントリーポイントであり、起動時のライフサイクルイベントを管理する。

**Integration Strategy**:
- **Modification Approach**: 既存の`app = FastAPI()`のインスタンス化を`app = FastAPI(lifespan=lifespan)`に変更し、新しい`lifespan`コンテキストマネージャを`main.py`内に追加します。
- **`lifespan` Context Manager**:
    - `os`と`webbrowser`モジュールをインポートします。
    - 起動時に`os.getenv("AUTO_OPEN_BROWSER")`の値を確認します。
    - 値が `'false'` でない場合に限り、`webbrowser.open("http://127.0.0.1:8000")` を実行します。

## Testing Strategy
- **Manual Tests**:
    1.  **通常起動**: ターミナルで `uv run uvicorn main:app --reload` を実行し、デフォルトブラウザで `http://127.0.0.1:8000` が自動的に開かれることを確認する。
    2.  **無効化して起動**: ターミナルで `AUTO_OPEN_BROWSER=false uv run uvicorn main:app --reload` を実行し、ブラウザが自動で開かれないことを確認する。
