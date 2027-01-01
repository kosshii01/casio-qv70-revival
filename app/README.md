# QV70 Studio 0.2.0

[日本語](#日本語) / [English](#english)

## 日本語

CASIO QV-70をWindows 11から直接読み出す、読み出し専用の試作GUIです。VMware、Windows XP、QV-LINKは不要です。

### 準備

- QV-70本体、純正シリアルケーブル、USB–RS-232C変換器（検証済みの通信経路はBUFFALO BSUSRC0705BS/N）。
- Windows 11側のFTDIドライバーでCOMポートを認識していること。VMwareや他のシリアル通信ソフトからUSBデバイスを切断してください。
- Python 3.10以上（tkinterを含む通常のWindows版）。

PowerShellで、このディレクトリに移動して以下を実行します。

```powershell
python -m pip install Pillow pyserial
python qv70_studio.py
```

### 操作

1. カメラをPLAYモードで起動し、USB変換器を接続します。
2. COMポートを選択して「カメラを読み込む」を押します。接続時に取得するのは枚数のみです。未取り込みの画像は番号で表示します。
3. 保存先と通信速度を指定し、読み込み時に全てチェックされた画像から不要なもののチェックを外して取り込みます。一括選択・解除、Spaceキー、Ctrl+Aに対応しています。保存できた画像のチェックは自動的に外れます。
4. 撮影データはタイムスタンプ付きの新しいフォルダーに、320×240のPNGのみで保存されます。既存のBIN/JPEGを削除することはありません。
5. 取り込んだ画像はプレビューできます。既存BINおよび検証済みのQV-LINK 2.6E/QV-70 CAMファイルも「BIN / CAMを開く」から変換できます。

PNGは先行実験で好評だった独自デコード（480×240 JPEG復元→RGB→Lanczosで320×240）を採用しています。機種固有補正は適用しません。CAM形式への再パッケージ、純正QV-LINKの色変換・補正再現、事前サムネイル取得はまだ実装していません。終了時にウィンドウの通常サイズ・位置・最大化状態、COMポート、速度、保存先を記憶します。Ver0.1.0以前のウィンドウサイズは記録されていないため今回の初回起動は標準サイズになる場合があります。

### 検証・注意事項

- 利用者提供の3枚のCAMペイロードでPNG出力を確認。独立取得した1枚は前回のBIN、復元JPEGおよびPNGの画素に完全一致しました。これらの撮影データはリポジトリに含みません。
- 疑似シリアル通信で応答、ブロック検証、終端ACK、破損時の中断、データ保護をテストしました。
- **GUIを介した実機通信およびWindows上のGUI動作は未検証です。** 先行PowerShellの実機通信で成功した設定・コマンドを採用しています。
- 9600bpsで接続確認後、選択速度（9600/19200/38400/57600/115200bps、初期値115200）にCBコマンドで一時的に切り替え、画像枚数を再確認します。正常終了時または画像間での中止時に9600bpsへ戻します。8N1、DTR有効、RTS無効。速度の切り替え・復帰は疑似通信で確認済みですが、実機の高速通信は未検証です。通信エラー時はカメラを電源OFF/ONしてから、速度を下げて再試行してください。20KBのデータを送る理論最短時間は9600bpsで約21秒、115200bpsで約1.7秒（プロトコルやUSB遅延は別）。実際の各画像の受信時間と実効速度を画面に表示します。カメラ内の画像を変更・削除するコマンドはありません。
- 中止は現在の画像転送が終わってから行います。通信エラー後はカメラを再起動して再読み込みしてください。成功したデータは残ります。
- 撮影日時が不明なため、EXIF撮影日時を捏造しません。保存フォルダー名は取込日時です。
- 画像のアップロードや外部ネットワークへの通信はありません。

テスト:

```powershell
python -m unittest -v
```

## English

A read-only experimental GUI for importing photos directly from a CASIO QV-70 into Windows 11 without VMware or QV-LINK. Requires the original serial cable, a working USB–RS-232 adapter and host driver, and Python 3.10+ with Tk.

Install Pillow and pyserial and run `python qv70_studio.py`. Close competing serial applications and release any VMware USB passthrough. Select the COM port and read the camera in PLAY mode. Check or uncheck individual entries or use the master checkbox; image previews appear after downloading. Successfully saved entries are automatically unchecked. Outputs are 320×240 PNG files only in a unique timestamped folder. Window geometry, maximized state, COM port, transfer speed, and output folder are remembered. The default pipeline preserves the previously validated independent rendering (480×240 JPEG reconstruction, RGB decoding, Lanczos resize). No camera-specific enhancement is applied.

Three private CAM payloads were tested offline; the independently transferred first payload reproduces the earlier BIN, JPEG and PNG pixels exactly. The mock serial and error-handling tests pass. Actual Windows GUI and camera operation from this application remain unverified. No delete/write commands, no cloud upload, no invented EXIF capture time. The CAM offset is only supported for the verified QV-70/QV-LINK 2.6E files. Camera-specific correction and prefetched thumbnails are not implemented. Baud negotiation temporarily switches from 9600 to the selected rate (up to 115200 bps, default) and confirms the count, then restores 9600 after normal completion or cancellation between photos. High-speed operation has not been tested on physical hardware; power-cycle and select a lower speed if needed. Per-image elapsed time and throughput are displayed. The mock negotiation/restore tests pass.

## References / attribution

- Ken-ichi HAYASHI, [QV-10 Serial Communications Protocol](https://www.asahi-net.or.jp/~xg2k-hys/qvprotocol-e.html), 1998 (unofficial protocol specification).
- [libgphoto2 CASIO driver](https://github.com/gphoto/libgphoto2/tree/master/camlibs/casio), especially `cam2jpgtab.h` and `camtojpeg.c`.
- This software has QVplay's source code (the JPEG framing/table constants adapted from QVplay 0.95 through libgphoto2). QVplay authors: Ken-ichi HAYASHI and Jun-ichiro “itojun” Itoh. Original converter/table notice: Jun-ichiro Itoh, freely redistributable; source may be used at one's own risk, with BSD-style or LGPL licensing as described in the original header. The imported constants are used under the BSD-style permission. See [original notice](https://github.com/gphoto/libgphoto2/blob/master/camlibs/casio/cam2jpgtab.h).
