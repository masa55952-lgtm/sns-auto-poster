========================================
SNS Auto Poster - クイックスタートガイド
========================================

【セットアップ手順】

1. 依存ライブラリをインストール
   > pip install -r requirements.txt

2. 設定ファイルを作る
   config_template.txt をコピーして config.txt にリネーム
   > copy config_template.txt config.txt

3. config.txt を編集
   - X / Threads / Anthropic のAPIキーを入力
   - キャラクター設定を書く
   - 投稿時間を設定

4. （任意）PDFを追加
   読ませたい本のPDFを pdfs/ フォルダに入れる

5. 起動
   > python main.py --generate   # 今日分の投稿を生成
   > python main.py --preview    # 内容を確認
   > python main.py              # スケジューラー起動（自動投稿開始）


【コマンド一覧】

  python main.py                # スケジューラー起動（通常運用）
  python main.py --generate     # 今日分の投稿を今すぐ生成
  python main.py --preview      # 今日分の投稿内容を表示（投稿しない）
  python main.py --post-now     # 未投稿分を今すぐ全投稿
  python main.py --build-kb     # PDFから知識ベースを再構築


【フォルダ構成】

  config.txt          ← あなたの設定ファイル（秘密）
  config_template.txt ← テンプレート（配布用）
  main.py             ← エントリーポイント
  generator.py        ← AI投稿生成
  poster.py           ← X/Threads投稿
  scheduler.py        ← 自動スケジューリング
  pdf_reader.py       ← PDF知識ベース構築
  config_loader.py    ← 設定読み込み
  requirements.txt    ← 必要ライブラリ
  pdfs/               ← ここにPDFを入れる
  posts/              ← 生成された投稿（日付.json）
  logs/               ← 投稿ログ
  data/               ← 知識ベースキャッシュ


【APIキーの取得先】

  X (Twitter) API  : https://developer.twitter.com/
  Threads API      : https://developers.facebook.com/docs/threads/
  Anthropic API    : https://console.anthropic.com/


【注意事項】

  - config.txt は絶対に公開しないこと
  - X APIは無料プランで投稿数に制限あり（月1500投稿）
  - Threadsは個人アカウントでもAPIが使える（Meta開発者登録が必要）
  - スケジューラーはPCが起動している間だけ動く
    24時間運用したい場合はVPS等のサーバーで実行すること
