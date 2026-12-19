# fuzukue-apps

[fuzukue](https://github.com/momota1029/fuzukue) v3 で、同じ原稿を開いたまま作業の種類に応じて切り替えられる四つのアプリです。各 `.yu` に画面、操作、保存する状態、会話で使う手引きをまとめています。一つだけ選んで使えます。

| アプリ | 最初に試すこと |
| --- | --- |
| [執筆 · studio.yu](studio.yu) | ［執筆方針］に読者と目的、文体、用語の表記を記入します。［ノート］にはメモと校正待ちの件数を残せます。 |
| [読解 · reading.yu](reading.yu) | ［読解］で出典の版・頁と疑問を記入し、［要再読で記録］を押します。［関係図］では二つの主張を根拠とともに結びます。 |
| [本 · book.yu](book.yu) | ［目次］に一行一章で章題を入力し、［カード］で定義や例を記録します。別の章に移り、［参照］に `C1` などの ID を指定して再利用できます。 |
| [研究 · research.yu](research.yu) | ［問い］に仮説、［根拠］に観察と出典を記録します。［査読］で修正や反論を記録した後、仮説を変えると再確認の案内が出ます。 |

## v3 で開く

アプリ一覧のある fuzukue v3 クライアント、接続先の v3 サーバー、`desk-v3` に対応する Yulang の `yumark-app` が必要です。紙面の組版には `yumark_canvas` と書体を使います。GitHub から取得する場合は端末に Git も用意します。

1. クライアントで原稿を開き、左下のアプリ一覧から［GitHub から追加］を選びます。
2. `momota1029/fuzukue-apps` を入力して［取得］を押します。改善案を元のリポジトリへ送る予定があれば、下の「改善案を送る」を先に参照してください。
3. 一覧から使いたい `.yu` を一つ選び、先頭の手引きも含めて内容を確認します。信頼できるものだけ［この端末で有効化］を押します。
4. アプリ一覧から `reading` などファイル名に対応する項目を選びます。中央で原稿を編集し、右側のタブで記録を読み書きします。

取得時にアプリは実行されません。有効化したファイルは端末に残り、原稿ごとの記録は接続先のサーバーに保存されます。外部アプリの記録はファイルの内容で区別されます。内蔵版や内容を変更した版には自動で引き継がれません。作業中の記録を読むには元の版に戻ります。

## 本ごとに説明の深さを変える

［本］で［目次］に読者と到達点を、［書き方］に文体・記法と既習事項・説明の深さを記録します。たとえば「一次関数は既習。絶対値は符号が変わるところを一度展開する」と書いてから、「この章の例を推敲して」と頼めます。既習の範囲を変えれば、同じ例でも、三角不等式の等号条件を使った短い説明を選べます。

手引きは依頼と原稿ごとの指定を優先します。指定がない所では、定義は同じ本の定義、証明は既存の証明と比べます。根拠をたどれなかった箇所は提案に添えて報告するよう促しています。採用前に本文と出典を確認してください。

## 会話と原稿

たとえば読解では、［材料］で該当範囲を選んでから「この節の仮定を一つずつ挙げ、結論との関係を説明して」と頼めます。出典をメモしただけでは、その資料の本文は渡りません。原稿の変更案は差分を読み、出典と照合してから採用します。

投稿時にはアプリ定義、作業中の原稿やノート、選択した材料をサーバーが扱います。外部モデルを使う設定では、モデルが読んだ内容が提供元に渡り得ます。手引きには共有してよい情報だけを書き、資料の利用条件も確認してください。メモやカードの操作だけならモデルは不要です。

## 開発と動作確認

リポジトリ直下で、起動済みの v3 サーバーに接続して手元の一ファイルを試せます。接続先は実際のアドレスに合わせます。

```sh
fuzukue-v3-client --connect 127.0.0.1:39741 --app reading.yu
```

- ファイルは UTF-8、拡張子は小文字の `.yu`、1 件 256 KiB 以内にします。単独で動くように書きます。
- 先頭の連続した `-- skill: ` 行が会話に渡す手引きです。空行で区切ってからコードを書きます。
- 中央の原稿欄は `\workspace{\editor("manuscript", "")}` です。右側のタブは `\inbox` で定義します。
- 空の `mcp::state()` で起動し、操作後に `show_app` へ渡した文字列の配列から復元できるようにします。項目の順序を変えた場合は、手引きの説明と以前の状態の読み込みも確認します。

次の Python 3 の例は、サーバーやモデルを使わず、手元の四つのアプリを空の状態で起動します。`yumark-app` を PATH に置き、リポジトリ直下で実行します。

```python
import json
import subprocess
from pathlib import Path

for name in ("studio", "reading", "book", "research"):
    source = Path(name + ".yu").read_text(encoding="utf-8")
    request = {"op": "resume", "source": source, "state": []}
    reply = subprocess.check_output(
        ["yumark-app", "desk-v3"],
        input=(json.dumps(request) + "\n").encode(),
        timeout=30,
    )
    frame = json.loads(reply)
    assert "error" not in frame, frame.get("error")
    workspace, *tabs = frame["screen"]
    assert workspace["children"][0]["id"] == "manuscript"
    print(name, [tab["id"] for tab in tabs])
```

変更したアプリは画面でも上の表の操作を試します。入力不足のままボタンを押したときに下書きが残るか、記録後に同じ原稿とアプリを開き直して復元できるかも確認します。

## 改善案を送る

### v3 の画面から送る

Fork に対応したクライアントと、端末でログイン済みの GitHub CLI が必要です。

1. ［GitHub から追加］で取得元に `momota1029/fuzukue-apps` を指定し、［Fork を確認］を押します。ここではまだ GitHub に変更を加えません。
2. 取得元、自分のアカウント、対象の `.yu` と内容を確認します。［公開 Fork を作成して有効化］を押すと自分の GitHub にリポジトリの公開 fork が作られ、選んだアプリを有効化できます。すでに自分の fork がある場合は［既存の Fork で有効化］を使います。アプリは取得元の表示された版から読み込まれます。
3. そのアプリの会話で改善を依頼し、変更案の差分を確認します。［Draft PR］の画面で変更ファイル、ブランチの作成先、提案先、タイトルと本文を確認して送信すると、自分の fork に新しいブランチができ、元のリポジトリに Draft PR が届きます。

［取得］で直接有効化した場合、Draft PR 用のブランチの作成先と提案先はどちらも取得元です。取得元への書き込み権限が必要です。小さな提案はアプリから Issue でも送れます。送信する内容に非公開の原稿やメモが入っていないか確認してください。

### Git で作業する場合

1. GitHub でこのリポジトリを fork し、自分の fork を clone して作業ブランチを作ります。
2. 対象の `.yu` を変更し、上の手順で試します。原稿、ノート、認証情報や端末固有のパスが差分に入っていないことを確認します。
3. 変更したファイルだけをコミットして自分の fork に push します。GitHub で元のリポジトリの既定ブランチ宛てに Pull Request を開き、変更の目的、試した操作、以前の記録への影響を書きます。

## 出典とライセンス

fuzukue v3 の内蔵アプリを収録しています。読解の関係図、カード ID による参照、査読対象の版の記録は、Yoshihito Nakajima の [labo-skills](https://github.com/yoshihito-nakajima/labo-skills) と [fuzukue](https://github.com/yoshihito-nakajima/fuzukue) の設計を参考にしました。執筆と推敲の指針は [本の執筆規則](https://github.com/yoshihito-nakajima/labo-skills/blob/97d29fea823e8167887687763f8d9441a49a305b/skills/book-harness/references/writing-rules.md) と [数学の説明](https://github.com/yoshihito-nakajima/labo-skills/blob/97d29fea823e8167887687763f8d9441a49a305b/skills/mathematical-exposition/references/mathematical-substance.md) を参考にしています。

Copyright (c) 2026 the fuzukue contributors

[MIT License](LICENSE-MIT) または [Apache License 2.0](LICENSE-APACHE) を選べます。[NOTICE](NOTICE) も参照してください。
