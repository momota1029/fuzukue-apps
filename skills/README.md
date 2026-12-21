# アプリのスキルを育てる

このディレクトリが標準スキルの原本です。アプリの画面や状態はルートの `.yu` ファイル、執筆や研究の進め方は下記の Markdown で管理します。スキルを変えるために fuzukue 本体の Rust コードを変更する必要はありません。

| 編集対象 | 使われる場面 |
| --- | --- |
| [共通](v3-manuscript/SKILL.md) | 4 アプリの文体、用語、量化、主張の強さ、出典 |
| [執筆](v3-writing/SKILL.md) | 論文、講義ノート、スライド、推敲 |
| [研究](v3-research/SKILL.md) | 研究の対話と研究ノート、仮説・反例・検算・査読 |
| [本](v3-book/SKILL.md) | 章の構成、読者の既習事項、カードの再利用 |
| [読解](v3-reading/SKILL.md) | 原文の読み方、図解、実装と式の対応 |

## 手元で試す

スキルに対応する v3 プレビューで使えます。信頼できる作業コピーのルートに移り、Linux・WSL のシェルでは `FUZUKUE_APPS_DIR="$PWD" fuzukue` として起動します。macOS では同じ環境変数を付けてアプリ内の `Contents/MacOS/fuzukue` を起動します。Windows PowerShell では `$env:FUZUKUE_APPS_DIR = (Get-Location).Path` を設定してから配布版の `Start.exe` を開きます。ターミナルで設定を解除すれば次回は通常の版に戻ります。

- 画面を変えるときは `studio.yu`、`research.yu`、`book.yu`、`reading.yu` を編集します。既存の状態配列を読み戻せるようにします。編集中の入力欄を確定すると、表示中のアプリが保存した定義を読み直します。
- 言葉や点検方法を変えるときは対応する `SKILL.md` を保存して、同じ材料と依頼でもう一度試します。次の送信から新しい版を使います。UTF-8、LF、32 KiB 以下とし、冒頭の name と description を残します。
- 対話で `/skill 研究` を送ると現在の内容を読めます。`/skill 執筆 追記 例には等号成立の条件も添える。` のような依頼はオフラインでも変更案になります。執筆・研究のアプリ内では名前を省けます。Codex を接続したアプリでは「このアプリのスキルを直して。反例の節に仮定を一つずつ照合する手順を入れて」のような推敲も依頼できます。
- ［変更案を見る］で差分を読み、［作業コピーに反映］で指定した作業コピーに保存します。作業コピーを指定していない場合は［この端末に反映］でプロファイルだけを更新します。スキルはそのアプリで今後開く原稿にも適用されます。個別の原稿に限る指定は原稿のメモや執筆方針に置いてください。

## 改善を共有する

標準アプリを連携すると、変更案の［Draft PR］からこのリポジトリにファイル単位で提案できます。連携時の公開版を基準にし、版が違う場合は送信を止めます。手元のブランチで作業する場合は、変更したファイルだけをコミットして通常の GitHub Pull Request を作成する方法もあります。変更した規則、架空の入力、変更前後の違いを書いてください。採用後は［連携する版を更新］でスキルを取り込めます。作業コピーを指定した場合はそのファイル、次に個人用の変更が優先されます。

スキルの全文は対話先のサーバーと生成モデルに渡ります。公開する提案に個人の原稿、私的な好み、履歴、未公開の研究結果、ローカルのパスや認証情報を入れないでください。表示、同期、接続、保存などの本体の不具合は設定の［GitHub］にある［本体に Issue を送る］から [fuzukue](https://github.com/momota1029/fuzukue/issues) に報告できます。

## 参考にした手引き

執筆の構成・用語・読者の想定、証拠の適用範囲、方法論文の読解、査読の版管理について、次の資料を照合し、アプリの選択資料・原稿・差分確認の仕組みに合わせて新たに記述しました。

- Yoshihito Nakajima 氏の [labo-skills](https://github.com/yoshihito-nakajima/labo-skills/tree/97d29fea823e8167887687763f8d9441a49a305b/skills) の mathematical-exposition、writing-harness、literature-harness、research-management、research-exploration
- 同氏の [fuzukue の執筆・方法・文献・スライドの手引き](https://github.com/yoshihito-nakajima/fuzukue/tree/a032dba529f928e96ccc72a63a2a18b5663cb4a9/skills) と [文章編集・証明・文献担当の役割](https://github.com/yoshihito-nakajima/fuzukue/tree/09e8ebaaa3d016790f87f5683bf73d82a1256666/agents)
- [momota1029/labo-skills](https://github.com/momota1029/labo-skills/tree/00acf1156f65adeb11019f4313372acf7ad1586c/skills) の paper-writing、paper-structure、research-management、book-harness
- [momota1029/fuzukue](https://github.com/momota1029/fuzukue/tree/90a0ac8a717719bd85d30325d18b64b8e5bbafc7/skills) の各ハーネスと [アプリの状態・動作](https://github.com/momota1029/fuzukue/tree/90a0ac8a717719bd85d30325d18b64b8e5bbafc7/crates/fuzukue/src/v3/apps)

本稿の指針はアプリから利用可能な範囲に限ります。外部のカード管理ツール、独立査読、形式証明の実行を済ませたことにはなりません。
