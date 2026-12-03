# Corne BLE SWD書き込み配線 EV5

KiCad 9.0.2。Left、Right 各フォルダーの Keyboard.kicad_pro を開く。回路図は左右共通、基板は各手専用。階層シート「AA boost supply」に単3昇圧回路がある。スイッチプレートは ../case/ev5/Left/SwitchPlate.dxf と ../case/ev5/Right/SwitchPlate.dxf（mm）。基板は4層、厚さ1.6 mm。USBデータ信号の配線が残る検討版。

## SWD書き込み

J3は基板裏面の1.27 mmピッチの接触ランド。四角いランドが1番。左右でピン番号と信号の対応は同じ。対応するポゴピン治具と、基板側のI/O電圧に対応するSWDプローブを使用する。

| J3 | 信号 | 接続先 |
|---|---|---|
| 1 | VTref | モジュールのVDD（U1.28）。プローブの基準電圧入力へ |
| 2 | SWDIO | U1.51 |
| 3 | SWDCLK | U1.53 |
| 4 | GND | 基板の共通GND |

裏面のシルクには、左右・版、SWDランド番号1～4、電池スイッチの AA ON／OFF を表示した。

基板にはUSB-Cまたは単3電池から給電する。VTrefは基板からプローブへレベルを知らせるための端子。プローブの電源出力はJ3.1に接続せず、J3.1とJ3.4の間を測ってプローブの対応範囲に入っていることを確認する。nRF52840の高電圧モードでは初期設定のVDDは公称1.8 V。書き込み対象に合った電圧で使用する。

SWDIOとSWDCLKを配線し、右側のGNDゾーンはステッチングビアで再接続した。両基板で、J3の4端子とU1の接続をKiCad上で確認した。実機のデバイス認識、フラッシュの書き込みと読み戻し、リセット後の起動は未確認。PCとUSBでの通信には、USBデータ信号の残配線と対応するファームウェアが必要。

## キー入力

片側21キー。SWnの端子1をK01～K21でU1のGPIOへ個別接続し、端子2を共通GNDへ接続する。左右で同じGPIO割り当てを用いる。GPIOは内部プルアップを有効にした入力として使い、非押下時High、押下時Low。ZMKの場合は `zmk,kscan-gpio-direct` の入力に `GPIO_ACTIVE_LOW | GPIO_PULL_UP` を指定する。具体的な対応は Key_GPIO_Map.csv。対応するRMKファームウェアは ../firmware/ に収録。左右ともビルド済み。実機への書き込みは未検証。

前版の主な部品配置を用い、キー信号の逃げと交差のために2つの内層を追加した。U1のアンテナ禁止領域は内層にも適用。既存の電源ネットの接続を維持し、キー用ビアとの離隔を確保するため、左のSYS_VDDH・VREF、右のAA_3V3の一部を引き直した。旧版の2層Gerberとその見積額はこの版に適用できない。

## 電源

アルカリ単3×1、設計入力0.9～1.7 V。BT1正極からMCP1640のVINとL1に給電。PCM12SMTRの共通端子がEN、ONで電池正極、OFFでR9（1 MΩ）がENをGNDに引く。電池とIC入力はOFF時も接続。SWノードはL1とU3の間。L1 4.7 µH、C1 10 µF、C2 22 µF。MCP1640の推奨下限は入力4.7 µF、出力10 µF。旧版は公称値が推奨下限と同じだったので、DCバイアスと容量公差の余裕を取った。採用品番は[部品資料](../assets/README.md)を参照。U3のFBにR1 976 kΩ（出力側）、R2 562 kΩ（GND側）。1.21 V × (1 + 976/562) ≈ 3.31 V。USB優先のTPS2116で、USB入力と電池昇圧出力を切り替えてMDBT50Q-1MV2のVDDHに供給。VBUS検出はUSB入力に接続。一次電池の充電回路は設けていない。電池側ONのままUSBを挿すと昇圧器も有効のまま。

C6・C7は各1 µF / X7R / 16 V / 0603。電源切替IC U2のVIN1・VIN2の近くに置き、コネクタ側・昇圧側のコンデンサも併用する。U2周辺のC3・R7・R8は配線スペース確保のため移動した。L1はCoilcraft XAL4030-472MEC（4.7 µH、最大高さ3.1 mm）。パッド形状と位置は置換前のKiCadフットプリントと同じ。ケース底面までの余裕を確認する。PCBA用BOM・CPLは今回のKiCadデータから再出力する。ホルダーBT1は引き続き後付け。

C4・C5をU1の近くに移し、各GNDパッドに前後面をつなぐビアを置いた。U1から新しく引いた枝の銅箔長はVDD用C4が左5.83／右6.17 mm、VBUS用C5が左3.31／右5.56 mm。右のC4は途中で内層を使う。USB入口のESD保護D1はGNDの3・8番を裏面で接続し、8番の近くからGND面へ落とした。USB挿抜時のVREF波形とESDの耐性は実機検証に残る。

## CAD導通チェック

左右の最新ネットリストを基板のパッドに照合し、KiCadのDRCで銅箔・ビア・GND面を含む未接続を確認した。以下の12ネットは左右とも未接続0件。

| 対象 | ネットと代表パッド |
|---|---|
| 電池から昇圧IC | AA_RAW（BT1.1 → U3.6）、BOOST_EN（SW23.2 → U3.3） |
| 昇圧ICの局所配線 | SW（U3.1～L1.2）、FB（U3.4～R1.2・R2.1） |
| 昇圧側から電源切替 | AA_3V3（U3.5 → U2.6・C7.1） |
| USB側から電源切替 | HOST_5V（J2のVBUS各端子 → U2.3・C6.1・U1.32）、PR_SEL（R7/R8分圧 → U2.4） |
| USB-C接続検出 | HOST_CC1（J2.A5 → R3.1・D1.4）、HOST_CC2（J2.B5 → R4.1・D1.5） |
| マイコン電源と共通リターン | SYS_VDDH（U2.2・U2.7 → U1.30）、GND、VREF（U1.28～C4.1・J3.1） |


## 機構

ホルダーは表面、BLEおよび昇圧部は裏面。 BT1の端子穴はタカチSN3-1PC単品図の中心線上、57.8 mmピッチとし、端子径0.8 mmに対して基板の穴径は1.15 mm。左のC6.2のGNDビアはペースト開口の外に移した。前版からホルダーを左右の中央側へ1.30 mm移動。スイッチをキー側へ約0.89 mm移動。BLEアンテナをキー列側へ向け、右手のみSW2のはんだパッドを避けるためモジュールを左手の鏡像に対し奥へ1.60 mm移動。両側でフットプリントのアンテナ禁止領域違反0件。スイッチ/USBと電池は従来どおり内向きポートと表面ホルダーを組み合わせる。SWDは背面に高さを取らないランド4点。

アンテナ先端からキー側に2.0 mmの銅箔ゾーン禁止範囲を追加した。追加区間内では配線・パッド・ビアを許容する。既存フットプリントのアンテナ直下の禁止範囲は全層に適用する。電池ホルダーの外に極性を表示した。逆向きの電池が接触するかは、基板へはんだ付けする前のホルダーで確認する。

ホルダー矩形16.4 × 57.2 mmの平面投影で、PCB内側外周との最短距離0.94 mm、18 mm角のキーキャップ外形との最短距離3.14 mm（内側親指キーは3.75 mm）。旧プレート開口ではホルダーとの重なり幅0.70 mm。新DXFではホルダー横の細い桟を除き、内側の縁まで切り欠いた。ホルダーとプレートの公称最短距離0.60 mm。18 mm角以外のキーキャップ、ホルダーの抜き差し、はんだ突起、底板、プレート剛性、USBケーブルの樹脂部分と操作ストロークは実機で確認する。ケース加工データは含まない。

キーソケットのSTEPモデルのZオフセットは1.715 mm。KiCad 9.0.2から出力したSTEPで、左右42個のソケットと基材の共通体積は0 mm³。通常キーSW2と回転した親指キーSW1について、左右のφ3 mm穴の中心を通る[断面図](SocketFitSections.svg)を収録した。採用品の現物とランド、実装原点は [#11](https://github.com/shono1103/borne/issues/11)・[#17](https://github.com/shono1103/borne/issues/17) で確認する。

## DRCと試作判定

左右ともERC 0件。DRCのクリアランス違反・警告および回路図と基板の整合性違反は0件。未接続は片側8件（USBデータ経路のみ）。左右とも21キーのGPIO・GNDと、電源ネットに未接続なし。DRC.json、ERC.txtに詳細を収録。

基板全体の最小配線幅と最小銅箔間隔は左右とも0.20 mm。積層構成とUSB差動ペアの配線幅・間隔は [#20](https://github.com/shono1103/borne/issues/20) で確定する。

J2にGCT USB4105-GF-Aを指定した。位置決め穴は公称0.65 mm。GNDランドのメーカー図面長1.15 mmを復元すると左右とも穴との離隔が0.233 mmとなり、設計下限0.25 mmを下回った。現行EV5では穴側を0.05 mm短縮した1.10 mmのランドを採用する。公称の銅箔離隔は約0.271 mm。初回PCBAでGND端子のはんだ濡れとシェル固定を確認する。[#16](https://github.com/shono1103/borne/issues/16)

SW23は基板端にかかる操作レバーのシルク図形を省略し、実装位置・外形・パッドを維持した。J2、SW23、U1のフットプリントをプロジェクト内に収録し、U1は既存の4層アンテナ禁止領域をライブラリにも反映した。

0.65 V起動は出力3.3 V・負荷1 mAにおける代表値。組立後は電池端子を1.5、1.2、0.9 Vとし、無線送信開始とUSB抜き差し時のAA_3V3、SYS_VDDHとリセット有無を観測。消耗電池は無負荷電圧に加え内部抵抗による電圧降下も再現する。電池駆動での待機電流、電池を外した状態でUSBを挿したときの電池端子への逆流も測定。電池・プレート・ケースを付け両手を置いた状態で左右間とPC間のパケットロス・再接続を確認する。基板中央寄りに残るアンテナは基板端配置より不利になり得る。

## PCBA向けBOM・CPL

リポジトリのルートで `python3 kicad/tools/export-pcba.py path/to/output` を実行する。Python 3 と KiCad CLI を使う。左右別に `Full-BOM.csv`、`JLCPCB-BOM.csv`、`JLCPCB-CPL.csv` が出る。BT1は手付け、J3は基板上のランドとして全体BOMに記録する。PCBA側の44リファレンスはすべて裏面。

BOMは回路図のメーカー型番と、判明したJLCPCB部品番号を出力する。Kailh CPG151101S11-16のCPLは、嘉立創EDA/EasyEDA公式ライブラリC5156480の原点と同じく2つのスイッチ接点穴の中心を使い、KiCadの角度でオフセットを回転する。通常キーと傾いた親指キーを含む左右42個で座標を照合した。発注前に実装プレビューで両端子の向きとランド位置を確認する。[JLCEDA](https://lceda.cn/) · [EasyEDA](https://easyeda.com/) · [#11](https://github.com/shono1103/borne/issues/11)

## 発注と初回通電

1. 基板・回路図・BOM/CPLを同じコミットから出力する。部品の在庫と最低購入数、J2のシェル脚を含む実装方法、U1とソケットのランド・向きを業者のプレビューで確認する。
2. BT1は基板へ取り付ける前に、単3を正方向と逆方向に入れて接点の導通を測る。逆向きでも接触する場合は、保護方法を決めるまで逆向きの電池を実装基板へ接続しない。初回の電池経路試験には電流制限付き電源を使う。[#15](https://github.com/shono1103/borne/issues/15)
3. USBを外して電池側から給電し、AA_3V3とSYS_VDDHおよびJ3のVTrefを測る。左右それぞれでSWDの認識・書き込み・読み戻し・再起動を確認する。左右のBLE入力を確認してから、低電圧・USB抜き差し・電波環境の試験に進む。[性能試験 #1](https://github.com/shono1103/borne/issues/1) · [無線試験 #2](https://github.com/shono1103/borne/issues/2)

USBでHIDやVialを使うには[#5](https://github.com/shono1103/borne/issues/5)の配線・リターンパスと[#13](https://github.com/shono1103/borne/issues/13)の抵抗選定が残る。

## 資料

部品別のメーカー資料とPDFの一括取得方法は [部品資料一覧](../assets/README.md) を参照。

- Nordicのカスタム基板書き込み https://nrfconnectdocs.nordicsemi.com/ncs/latest/nrf/app_dev/device_guides/custom/programming_custom_board.html
- SEGGERのVTref https://kb.segger.com/VTref
- GCT USB4105 推奨ランド図 https://www.mouser.com/catalog/specsheets/Global_Connector_Technology_usb4105.pdf
- kbd.pretty 内の USB4105_16P_Corne、SW_SPDT_PCM12_Corne、Raytac_MDBT50Q_Corne_4L は KiCad Community の Connector_USB、Button_Switch_SMD、RF_Module を改変。KiCadライブラリの著作権・ライセンスは LICENSE_KICAD_FOOTPRINTS.txt を参照。
- ZMKの直接GPIO入力 https://zmk.dev/docs/config/kscan
- Coilcraft XAL4030-472MEC https://www.coilcraft.com/en-us/products/power/shielded-inductors/molded-inductor/xal40xx/xal4030-472/
- Microchip MCP1640/B/C/D datasheet https://www.microchip.com/en-us/product/MCP1640
- TI TPS2116 https://www.ti.com/lit/ds/symlink/tps2116.pdf
- Raytac MDBT50Q-1MV2仕様書 §2.3 https://akizukidenshi.com/goodsaffix/MDBT50Q-1MV2.pdf
- タカチ SN-PC https://www.takachi-el.co.jp/assets/attachments/images/sn-pc_catalog.pdf
- 元のキーボード https://github.com/foostan/crkbd

## キーLED省略版
左右とも21キー。LED用の穴・開口・実装部品は0個。フットプリントのLED位置を示す製造図の矩形を除去した。各キーには中央軸・位置決め・接点用の非めっき穴5個と、ソケットをはんだ付けする面実装パッド2個がある。
