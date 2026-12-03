# borne

Corneをベースにした単3電池駆動の無線分割キーボード。片手21キー、左右合計42キー。左手の親機が右手の入力をBLEで受け取り、PCに送ります。

| 対象 | 開くファイル | 状態 |
|---|---|---|
| KiCad基板・回路図 | [左手](kicad/Left/Keyboard.kicad_pro)・[右手](kicad/Right/Keyboard.kicad_pro) | EV5、4層。GPIO・電源・SWDのCAD導通を確認 |
| ケース・プレート | [機構データ一覧](case/README.md) | EV5用の左右プレートDXFと、比較用のCorneケースSTEP |
| ファームウェア | [ビルド・書き込み・操作手順](firmware/README.md) | RMK v0.9.0、ファームウェア v0.2.0、Vial対応 |

## 試作の状態

EV5は左右ともUSB D+/D−が各8件未配線です。初回試験はSWDで左右のHEXを書き込み、単3電池で起動してBLEを確認する構成です。実機での書き込み、BLE入力、電池寿命、ケース組み付けは未検証です。基板の検査結果は [KiCadの設計メモ](kicad/README.md) にあります。

初回PCBAでは部品の品番と実装プレビューを照合し、電池投入前にSWD治具と電源を切り分けて確認します。[発注・初回通電の確認項目](kicad/README.md#発注と初回通電)

## 開発

ファームウェアの作業ディレクトリは `firmware/` です。同ディレクトリで `python3 tools/verify.py` を実行すると、42キーの割り当て、親機に組み込んだVial定義、左右のHEXを検査できます。リポジトリ直下のGitHub Actionsワークフローはビルドとキー入力シミュレーションを実行します。

本家Corneの設計者はfoostanです。Corne由来のデータ、KiCadフットプリント、RMKと依存ライブラリのライセンス表示は各ディレクトリに収録しています。
