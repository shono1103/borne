# ケースとプレート

| データ | 用途 |
|---|---|
| [EV5 左プレート](ev5/Left/SwitchPlate.dxf)・[右プレート](ev5/Right/SwitchPlate.dxf) | 単位mm。単3ホルダー横を切り欠いたEV5用スイッチプレートの加工輪郭 |
| [Corne 3×6 左ケース](reference/corne-3x6/left.step)・[右ケース](reference/corne-3x6/right.step) | Corne本家の3D形状。基板外形、ねじ、ケース形状を比較するための参照モデル |

EV5専用の完成筐体STEP・STLは未作成です。本家ケースのUSB開口と底面スペースについて、EV5との適合は未確認です。EV5ではUSB-Cとスライドスイッチが内向きで、基板の裏にBLEモジュールと高さ3.1 mmのコイル、表に単3ホルダーがあります。底板、USBプラグの抜き差し、電池交換時の指の通りを確認してから筐体寸法を確定します。

参照ケースは foostan/crkbd のコミット af817cc610bf369fbeaaeac256309425c60d6f2b に含まれる cases/3x6 の未改変データです。ライセンス文書はSTEPと同じディレクトリにあります。

[Corne 3×6 ケースの出典](https://github.com/foostan/crkbd/tree/af817cc610bf369fbeaaeac256309425c60d6f2b/cases/3x6)
