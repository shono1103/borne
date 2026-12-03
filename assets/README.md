# borne EV5 部品資料

左右の `Keyboard.kicad_sch` のネットリストを基に整理した。表のリファレンスは左右共通。発注時はメーカー資料で注文型番とパッケージを再確認する。

## 型番指定済み

| 参照 | メーカー・型番 | 確認箇所 | 資料 |
|---|---|---|---|
| U1 | Raytac MDBT50Q-1MV2 | チップアンテナ版の外形、ピン割り当て、全層のアンテナ禁止領域、REG0 LDOの回路例 | [仕様書 Rev. L](https://www.raytac.com/download/index.php?index_id=43) · [同版PDF（LCSC）](https://atta.szlcsc.com/upload/public/pdf/source/20230606/35774BD2C96BA53AFB7E2DA8EC789E8F.pdf) |
| U2 | Texas Instruments TPS2116DRLR | DRLパッケージ、優先切替の分圧、入出力コンデンサの配置 | [データシート](https://www.ti.com/lit/ds/symlink/tps2116.pdf) |
| U3 | Microchip MCP1640T-I/CHY | SOT-23-6、MCP1640の起動条件、負荷切断、推奨レイアウト | [データシート DS20002234E](https://ww1.microchip.com/downloads/aemDocuments/documents/APID/ProductDocuments/DataSheets/MCP1640-Family-Data-Sheet-DS20002234E.pdf) |
| D1 | Texas Instruments TPD4E05U06DQAR | 4チャネル品のDQAピン表、推奨ランド、ESD電流の帰路 | [データシート](https://www.ti.com/lit/ds/symlink/tpd4e05u06.pdf) |
| J2 | GCT USB4105-GF-A（C3020560） | 標準金フラッシュ、シェル脚0.95 mm。USB4105-15-Aとは接点めっきの指定が異なり、外形・ピン・推奨ランドは共通 | [製品図](https://gct.co/files/drawings/usb4105.pdf) |
| L1 | Coilcraft XAL4030-472MEC | 4.7 µH品の定格・DCR、XAL4030の高さと推奨ランド | [製品ページ](https://www.coilcraft.com/en-us/products/power/high-voltage-inductors/xal/xal40xx/xal4030-472/) · [シリーズデータシート](https://www.coilcraft.com/getmedia/6adcb47d-8b55-416c-976e-1e22e0d2848c/xal4000.pdf) |
| SW23 | C&K PCM12SMTR | SPDTの共通端子、操作方向、取付寸法 | [PCMシリーズデータシート](https://www.littelfuse.com/assetdocs/littelfuse-ck-slide-pcm-series-datasheet?assetguid=d2f6a96c-7a9a-4c4e-a5aa-4fe3075dffe5) |
| BT1 | タカチ SN3-1PC | 単3×1本、電池端子の位置と極性、外形。手実装 | [単品図](https://www.takachi-enclosure.com/assets/attachments/images/SN3-1PC.pdf) · [製品ページ](https://www.takachi-el.co.jp/products/SN-PC) |

## ソケット・受動部品・基板上のランド

| 参照 | KiCadの指定 | 資料・決定事項 |
|---|---|---|
| SW1〜SW21 | Kailh CPG151101S11-16（C5156480） | [メーカー仕様書](https://www.kailhswitch.com/Content/upload/pdf/202215927/CPG151101S11-16.pdf?rnd=109)。CPLはソケット中心を使用。現物と実装プレビューは [#11](https://github.com/shono1103/borne/issues/11) で確認する。差し込むMX互換スイッチは別手配。 |
| C1、C3、C4 | Murata GRM21BZ71E106KE15L（C237493） | 10 µF、25 V、X7R、0805。各印加電圧は電池入力最大1.7 V、SYS_VDDH最大5.5 V、VREF公称1.8 V。 |
| C2 | Murata GRM21BZ71A226ME15L（C907991） | 22 µF、10 V、X7R、0805。[DCバイアス特性](https://ds.murata.com/simsurfing/mlcc.html?partnumbers=%5B%22GRM21BZ71A226ME15%22%5D)。3.3 Vでの容量低下に余裕を取り、昇圧出力の目標実効容量は10 µF以上。 |
| C5 | Murata GRM21BR71E475KA73L | 4.7 µF、25 V、X7R、0805。USB VBUS用。[仕様書](https://search.murata.co.jp/Ceramy/image/img/A01X/G101/ENG/GRM21BR71E475KA73-01.pdf) |
| C6、C7 | Murata GRM188R71C105KA12D（C97890） | 1 µF、16 V、X7R、0603。左右ともU2の両入力に使う。 |
| R1〜R9 | 976 kΩ、562 kΩ、5.1 kΩ×2、27 Ω×2、316 kΩ、100 kΩ、1 MΩ。すべて0603 | 許容差は回路図を参照。R5/R6の採用値と実装有無は [#13](https://github.com/shono1103/borne/issues/13) で確認する。 |
| J3 | SWD接触ランド4点、1.27 mmピッチ | PCB上の露出ランド。端子順と電圧は [KiCadの説明](../kicad/README.md#swd書き込み) を参照。 |

U1内部のSoCに関するUSB、電源、SWDの詳細は [Nordic nRF52840 Product Specification v1.9](https://docs-be.nordicsemi.com/bundle/nRF52840_PS_v1.9/raw/resource/enus/nRF52840_PS_v1.9.pdf) を参照。

## PDFをまとめて取得する

Python 3 と curl を使う。リポジトリのルートから `python3 assets/download-datasheets.py` を実行する。上の表にある型番指定済み8点のPDFと、ソケット候補1点のPDFが `assets/datasheets/` に入る。メーカー資料の参照先をGitで管理し、ダウンロードしたPDFは取得した環境に置く。
