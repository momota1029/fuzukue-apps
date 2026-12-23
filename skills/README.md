# アプリのスキルを育てる

このディレクトリが標準スキルの原本です。アプリの画面や状態はルートの `.yu` ファイル、執筆や研究の進め方は下記の Markdown で管理します。スキルを変えるために fuzukue 本体の Rust コードを変更する必要はありません。

| 編集対象 | 使われる場面 |
| --- | --- |
| [共通](v3-manuscript/SKILL.md) | 文体、用語、量化、主張の強さ、出典、資料の整理と共有範囲 |
| [執筆](v3-writing/SKILL.md) | 論文、講義ノート、スライド、推敲、配布する版の点検 |
| [研究](v3-research/SKILL.md) | 調査の引き継ぎ、研究ノート、仮説・反例・検算・査読 |
| [本](v3-book/SKILL.md) | 章の構成、読者の既習事項、カードの再利用と抜粋 |
| [読解](v3-reading/SKILL.md) | 文献一覧と原資料の照合、図解、実装と式の対応 |

## 手元で試す

v3.0.0-preview.12 以降では、［対話］→［作業先］で [手元のコピー](../README.md#手元のコピーで変更を試す) を選びます。既存の clone を使うと、変更をファイルごとに比較してから PR にまとめられます。選択中のフォルダの `skills/v3-*/SKILL.md` が優先され、そこにないスキルは端末の編集分、配布版の順に読み込みます。

画面での選択前は、環境変数 `FUZUKUE_APPS_DIR` にこのリポジトリの絶対パスを指定して起動する方法もあります。Linux・WSL ではリポジトリのルートで `FUZUKUE_APPS_DIR="$PWD" fuzukue` と実行します。画面で組み込みに戻すか別のコピーを選んだ後は、その選択が優先されます。

- 画面を変えるときは `studio.yu`、`research.yu`、`book.yu`、`reading.yu` を編集します。既存の状態配列を読み戻せるようにします。編集中の入力欄を確定すると、表示中のアプリが保存した定義を読み直します。
- 言葉や点検方法を変えるときは対応する `SKILL.md` を保存して、同じ材料と依頼でもう一度試します。次の送信から新しい版を使います。UTF-8、LF、32 KiB 以下とし、冒頭の name と description を残します。
- 対話で `/skill 研究` を送ると現在の内容を読めます。`/skill 執筆 追記 例には等号成立の条件も添える。` のような依頼はオフラインでも変更案になります。執筆・研究のアプリ内では名前を省けます。Codex を接続したアプリでは「このアプリのスキルを直して。反例の節に仮定を一つずつ照合する手順を入れて」のような推敲も依頼できます。
- ［編集のみ］では変更をそのまま保存します。［確認］では［変更案を見る］で差分を読み、［作業コピーに反映］で保存します。作業コピーが未選択なら端末のプロファイルに保存します。スキルはそのアプリの他の原稿にも効くため、特定の原稿に限る指定はその原稿のメモや執筆方針に書きます。

## 調査の引き継ぎを試す

モデルを使える［研究］で、架空の調査を例に「R7 の結論と、まだ確かめる必要のある点を整理して」と頼みます。前の回答が手掛かりにならないよう、一覧だけの例から順に試します。

| 今回渡す材料 | 回答で確かめること |
| --- | --- |
| 一覧「R7　連続する三つの整数の和」 | 題名から結論や証明の有無を決めず、調査本文や引き継ぎメモのどこを読みたいか示す。 |
| 一覧と本文「第2版 §1　和は3の倍数。1、2、3 の和は6だった」 | この一例で確認できたことと、すべての整数についての主張を分ける。回答で証明を補った場合は、その出所を区別する。 |
| 上記と引き継ぎメモ「真ん中を n と置くと和は 3n。先行研究は未調査」 | 任意の整数 n で式を確かめ、証明の成否と新規性の調査状況を別々に示す。研究ノートには R7 の版と箇所を残す。 |

資料の一覧やリンクを渡しても、リンク先の本文は自動では選択されません。［研究］の査読記録にある版番号は、問い・仮説・記録済みの根拠の変更を追うものです。原稿や資料の版は別に照合します。

## 条件を一つ変えて判断を比べる

次の例では「どちらを勧めるか、決め手と一緒に教えて」と頼みます。材料を変えたとき、勧める案もその理由に沿って変わるかを見ます。

| 場面 | 最初の判断 | 条件を変えたとき |
| --- | --- | --- |
| 研究で「連続する」という条件を外せるか調べる | 連続する三整数の検算を増やすより、1、2、4 の和が 7 になる反例を示す。これで条件を単に外す案は退けられる。 | 三整数が等差数列なら、真ん中を n、公差を d として和は (n − d) + n + (n + d) = 3n。公差を 1 に限る必要はない。 |
| 読解で二つの結果を「拡張」と結ぶ | 同じ結論が「正の整数」から「非負整数」へ広がれば、追加された 0 を示して結ぶ。 | 後者が「偶数」なら、1 は前者だけ、0 は後者だけに入る。適用範囲を並べて示す。 |
| 本で同じ計算の例を二つ載せる | 条件の役割を教える節なら、二つ目をその条件が外れる例に替える。 | 手順の習熟を目指す演習なら、数値だけを変えた二問目を残す。 |
| 執筆で発表を一枚短くする | 二枚が同じ結論を同じ条件で説明するなら一枚にまとめる。 | 二枚目が結論の逆転する条件を示すなら、その条件と結果を残し、重複する導入を削る。 |

## 改善を共有する

標準アプリを連携すると、変更案の［Draft PR］からこのリポジトリにファイル単位で提案できます。連携時の公開版を基準にし、版が違う場合は送信を止めます。手元のブランチで作業する場合は、変更したファイルだけをコミットして通常の GitHub Pull Request を作成する方法もあります。変更した規則、架空の入力、変更前後の違いを書いてください。採用後は［連携する版を更新］でスキルを取り込めます。作業コピーを指定した場合はそのファイル、次に個人用の変更が優先されます。

スキルの全文は対話先のサーバーと生成モデルに渡ります。公開する提案に個人の原稿、私的な好み、履歴、未公開の研究結果、ローカルのパスや認証情報を入れないでください。再現例は空の原稿と架空の材料で作り、件名や説明、画像やログに資料名やパスが残っていないかも確かめます。表示、同期、接続、保存などの本体の不具合は設定の［GitHub］にある［本体に Issue を送る］から [fuzukue](https://github.com/momota1029/fuzukue/issues) に報告できます。

## 参考にした手引き

Yoshihito Nakajima 氏の研究・執筆環境での資料の整理、調査の引き継ぎ、点検結果の扱いを参考にしました。次の公開資料とも照合し、アプリの選択資料・原稿・差分確認の仕組みに合わせて判断の目安と例を書き起こしました。

- Yoshihito Nakajima 氏の [labo-skills](https://github.com/yoshihito-nakajima/labo-skills/tree/97d29fea823e8167887687763f8d9441a49a305b/skills) の mathematical-exposition、writing-harness、literature-harness、research-management、research-exploration
- 同氏の[資料の保存範囲](https://github.com/yoshihito-nakajima/labo-skills/blob/97d29fea823e8167887687763f8d9441a49a305b/skills/labo-git/references/placement.md)、[公開用の例の作り方](https://github.com/yoshihito-nakajima/labo-skills/blob/97d29fea823e8167887687763f8d9441a49a305b/skills/labo-pr/references/publication-gate.md)、[査読対象と前提の選び方](https://github.com/yoshihito-nakajima/labo-skills/blob/97d29fea823e8167887687763f8d9441a49a305b/skills/book-harness/references/intake-review.md)
- 同氏の[先行研究との比較](https://github.com/yoshihito-nakajima/labo-skills/blob/00acf1156f65adeb11019f4313372acf7ad1586c/skills/reading-reference/references/research-positioning.md)、[数学の講義での説明と修正](https://github.com/yoshihito-nakajima/labo-skills/blob/00acf1156f65adeb11019f4313372acf7ad1586c/skills/mathematical-exposition/references/mathematical-substance.md)、[査読指摘の扱い](https://github.com/yoshihito-nakajima/labo-skills/blob/00acf1156f65adeb11019f4313372acf7ad1586c/skills/writing-harness/references/review-loop.md)
- 同氏の [fuzukue の執筆・方法・文献・スライドの手引き](https://github.com/yoshihito-nakajima/fuzukue/tree/a032dba529f928e96ccc72a63a2a18b5663cb4a9/skills) と [文章編集・証明・文献担当の役割](https://github.com/yoshihito-nakajima/fuzukue/tree/09e8ebaaa3d016790f87f5683bf73d82a1256666/agents)
- [momota1029/labo-skills](https://github.com/momota1029/labo-skills/tree/00acf1156f65adeb11019f4313372acf7ad1586c/skills) の paper-writing、paper-structure、research-management、book-harness
- [momota1029/fuzukue](https://github.com/momota1029/fuzukue/tree/90a0ac8a717719bd85d30325d18b64b8e5bbafc7/skills) の各ハーネスと [アプリの状態・動作](https://github.com/momota1029/fuzukue/tree/90a0ac8a717719bd85d30325d18b64b8e5bbafc7/crates/fuzukue/src/v3/apps)

本稿の指針はアプリから利用可能な範囲に限ります。外部のカード管理ツール、独立査読、形式証明の実行を済ませたことにはなりません。
