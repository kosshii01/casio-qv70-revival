# CASIO QV-70 Revival — 1997年のデジタルカメラを2027年に使う

[English](README.en.md) | 日本語

1997年発売のCASIO QV-70を、Windows 11上のWindows XP仮想マシンで再び使えるようにした記録です。撮影、RS-232C経由の画像転送、4形式での一括書き出し、USB変換ケーブルの自動接続まで、実際に確認した手順と失敗をまとめています。

**実験日：2027年1月1日／対象：CASIO QV-70の1個体。** 他機種や他のVMwareバージョンでの動作を保証するものではありません。本プロジェクトはCASIO、BUFFALO、VMware各社の公式プロジェクトではありません。

## 1. なぜ今、QV-70なのか

私にとってデジタルカメラは、まず物事を記録する道具だった。中学生の頃はCASIOのコンパクトカメラを持って博物館や水族館を訪れ、気になったものを片っ端から撮影していた。今でも当時の写真をPCの壁紙にしている。人物を美しく見せるというより、対象を淡々と記録するような無機質な写りに愛着がある。

2026年末、リユース店で小型デジタルカメラ「Emote」を550円で購入した。箱には640×480ピクセルと記載されていたが、試してみると私が期待した初期デジカメの荒さは意外なほど少なかった。自撮り用カメラも備えていた一方、画角はかなり狭く、内蔵メモリーの写真を取り出せなかった。以前330円前後で買ったYSN表記のDXSIは、Windows XPで転送でき、筋状のノイズを含む粗い画質が魅力だった。ただし、ノイズの電源由来説はまだ仮説である。

目標は、液晶画面の付いた本当に古いデジカメ。QV-10やQV-11、初期トイデジの作例を検討し、最終的には付属ケーブルが揃ったQV-70を選んだ。

さらに、2026年にはAI向けデータセンター需要などを背景にフラッシュメモリー関連製品の値上げが相次いだ。外部メモリーカードを買わなくて済むカメラならどうだろう。もちろんこれは企画上の逆説であり、変換ケーブルの費用や転送の手間を考えると経済的に有利と実証したわけではない。

## 2. 購入した個体

メルカリで2,780円。カメラ本体、CASIO製シリアルケーブル、黄色RCA端子の専用ビデオケーブル、ソフトケースが揃っていた。乾電池は説明上は付属しないはずだったが、実際には付いてきた。出品時点で通電、液晶、撮影は確認済み、ケーブルは未確認扱いだった。受領後、撮影とシリアル転送を確認し、受取評価を行った。ビデオケーブルは未検証である。

## 3. 製品と仕様

QV-10は1995年に登場し、撮った画像をその場で液晶画面で確認できる消費者向けデジタルカメラの普及を促した。QV-70は1997年8月21日に発表され、同月23日に発売された。QV-11の基本仕様を引き継ぎながら、シリーズで初めて光学ファインダーを搭載し、液晶を消して省電力撮影できるようになった。QV-11比で体積は約67%、重量は約88%となった（当時のPC Watch報道）。初期QVシリーズの後継だが、内部基板がQV-10/11と同一であることや製造上の経緯は確認していない。

以下は日本語取扱説明書pp.90–92および当時の報道による公称仕様。価格38,000円は当時の発表記事を参照。

| 項目 | 仕様 |
|---|---|
| 撮像素子 | 1/5型CCD、総25万画素 |
| PC出力 | 320×240、76,800画素、4:3 |
| 記録 | 内蔵2MBフラッシュ、最大96コマ、JPEGベース |
| レンズ | 5.2mm F2.8、固定焦点、標準／マクロ切替 |
| 絞り | F2.8・F8の手動切替 |
| 撮影距離 | F2.8 標準0.6–3m／マクロ12–14cm、F8 標準0.4m–∞／マクロ10–18cm |
| 測光・露出 | CCDによるTTL中央重点測光、絞り優先AE、±2EV（0.25EV刻み） |
| シャッター | 電子式、1/8–1/4000秒、自動 |
| ホワイトバランス | 自動 |
| セルフタイマー | 10秒 |
| 液晶 | 1.8型カラーTFT、61,380画素、公称値 |
| 入出力 | デジタル端子、NTSCコンポジット映像出力、外部電源 |
| 電源 | 単3アルカリ／リチウム乾電池3本、指定ACアダプター |
| 寸法・質量 | 103×66×34mm、約150g（電池なし） |

撮影時の光学ズームやAFはない。ZOOMボタンは再生時の拡大用で、露出補正ボタンと混同しないこと。F8へ手動切替すると被写界深度が深くなる。撮影可能距離の範囲を守り、光量警告に応じて絞りを選ぶ。35mm換算画角はセンサー有効寸法・実際の画角の検証ができていないため、断定しない。QV-70の固定レンズ部はQV-10/11のようには回転しない。

## 4. 動作環境と用意するもの

| 項目 | 今回の環境 |
|---|---|
| ホスト | Windows 11、x64、AMD Ryzen 7 9700X、32GB RAM、RTX 5060 Ti 16GB |
| 仮想化 | VMware Workstation（画面上の仮想ハードウェア互換性はWorkstation 17.5以降。アプリの厳密なビルドは未記録） |
| ゲスト | Windows XP Professional、メモリー4GB、1 vCPU、IDE仮想HDD 40GB |
| カメラ側 | CASIO純正PC接続ケーブル（9ピンD-sub、正確な型番は未確認。説明書のPC/AT用はQC-1D） |
| 変換ケーブル | BUFFALO BSUSRC0705BS/N（0.5m、RS-232C、FTDI FT231X系） |
| XPドライバー | BUFFALO BSUSRC07 Ver.2.08.24、bsusrc07-2.08.24.exe |
| 転送ソフト | QV-LINK 2.6E、LK-12Sの1998年版CD-ROMから導入 |
| COMポート | COM3（この環境のみ。番号は環境依存） |
| 電源 | 単3乾電池3本。長時間転送ではメーカー指定ACアダプターも推奨 |

接続は以下の順。TTLレベルのUSB-UARTケーブルや黄色RCAケーブルをシリアル用に代用しない。

```mermaid
flowchart LR
  Q["QV-70 DIGITAL端子"] --> C["CASIO PC接続ケーブル"]
  C --> U["USB–RS-232C変換"]
  U --> W["Windows 11 / VMware USB passthrough"]
  W --> X["XP: USB Serial Port (COM3)"]
  X --> L["QV-LINK 2.6E"]
  L --> F["CAM / BMP / TIFF / JPEG"]
  F --> S["共有フォルダー → ホスト"]
```

Windows XPはサポート終了OSであるため、ネットワークは切断し、出所を確認したドライバー・ソフトだけを用いる。ネットから取得したファイルはホスト側で検査する。第三者のソフト・OS・CDイメージ・プロダクトキーはこのリポジトリで配布しない。

## 5. 新規構築：最短の手順

### 5.1 XPを起動し、ファイルを準備

既存または正規のインストール媒体で構築したXPを使用する。VM起動に問題がなければ後述の復旧作業は不要。VMware Toolsの共有フォルダー機能を設定しておくと、転送した写真やインストーラーの受け渡しが楽になる。

1. BUFFALO公式の[BSUSRC07 Ver.2.08.24](https://www.buffalo.jp/support/download/detail/?dl_contents_id=62339)を入手・展開する。
2. XPに展開済みの `CDM 2.08.24 WHQL Certified` フォルダーを渡す。
3. QV-LINK 2.6 LK-12SのCDを用意する。今回利用したアーカイブの所在は[Internet Archive](https://archive.org/details/casioqvlink2.6lk12s1998)（権利・利用条件を確認）。ISOを仮想CD/DVDに接続する。
4. XP内でCDの `SETUP.EXE` を実行し、QV-LINKをインストールする。現代の64ビットWindowsで古いセットアップが実行できない場合のためにもXPを使った。

### 5.2 USB機器をXPへ接続する

ホストのUSBポートへ変換ケーブルを挿し、VMware上部の「仮想マシン → 取り外し可能デバイス → Future Devices USB HS SERIAL CONVERTER（表示名は異なることがある）→ 接続（ホストから切断）」を選ぶ。ホスト側とゲスト側が同時に同じ機器を使うわけではない。

XPの新しいハードウェア検出ウィザードでWindows Updateを使わず、特定の場所からドライバーを探す設定にし、上記ドライバーフォルダーを指定する。最初にUSB Serial Converter、次にUSB Serial Portが検出されるため、両方について導入する。今回の実機では正常に認識した。

XP内で「ファイル名を指定して実行」に `devmgmt.msc` を入力。「ポート（COMとLPT）」にUSB Serial Port (COM3)があればよい。COM番号が異なればその番号を以降の設定に使う。

### 5.3 QV-LINKから画像を取り出す

1. カメラとPC接続ケーブルをつなぎ、安定した電源でカメラをPLAYモードにする。
2. QV-LINKを起動。File → Preferencesの通信設定でCOM3を選択し、通信テストを実施。
3. カメラアルバムを開き、サムネイルを読み込む。
4. カメラ画像の一括バックアップ（Back Up Camera Images）を開く。Folder/Drivesで保存先を選び、必要ならNew Albumで新規保存先を作る。Image FormatでCAMを選択し、OKで書き出す。
5. 同じ手順で必要な形式（BMP、TIFF、JPEG）を書き出す。各8枚の書き出しを実機で確認した。設定画面で選べる場合、各形式で同じ名前を使い、拡張子で区別する。
6. 出力ファイルを実際に開き、枚数と内容を確認してからカメラ内の画像を消去する。

通信中はカメラの電源、REC/PLAYスイッチやケーブルを操作しない。電池残量が心配なら先に交換する。メモリーリセットは通常の転送手順には不要で、データ破壊の可能性がある。

### 5.4 Windows 11へコピー

XP内の保存先は例として `C:\QV70_CAM` とする。VMwareの共有フォルダー名をDownloadsにしているなら、XPのエクスプローラーから `\\vmware-host\Shared Folders\Downloads` を開く。そこへ写真をコピーするとホスト側の指定ディレクトリに現れる。古いQV-LINKのダイアログがUNCパスを扱えない場合も、いったんゲスト内に保存してからコピーすればよい。この2箇所へのデスクトップショートカットを作ると便利。

ホスト側の保存先は撮影日別に整理し、インストーラーは撮影データとは分ける。XPの仮想CDを使用中なら、ISOを移動する前に取り出しておく。環境全体のバックアップはXPを完全にシャットダウンしてから行う。

## 6. 実際に発生した障害と解決

### 6.1 既存XPが起動できなかった

当初の仮想マシンはサスペンド状態で、VMCIカーネルデバイスを開けない、DevicePowerOn失敗、VMFeatureのグラフィックス要件を満たせないという複数のメッセージが表示された。

管理者PowerShellから以下のWindowsサービスを確認・起動した（1コマンドずつ実行）。

```powershell
sc.exe query vmci
sc.exe query VMAuthdService
sc.exe query VMUSBArbService
sc.exe start vmci
sc.exe start VMAuthdService
sc.exe start VMUSBArbService
```

VMCIは当初STOPPED、手動起動後RUNNING。VMAuthdServiceは当初終了コード1067、VMUSBArbServiceもSTOPPEDだったが、手動起動後はいずれもRUNNINGになった。PowerShellの入力に出力ログやプロンプトを誤って貼り付けるとParserErrorになる。コマンドだけを実行すること。

ただしサービスを起動しただけではVMは復旧しなかった。VMX設定を変更した際、一度「VMXファイルが壊れています」となり、設定ファイルのバックアップと文字コード維持が重要だと分かった。

最終的にVMwareを終了し、バックアップを確保したうえで、以下の設定に変更した。

```ini
vmci0.present = "FALSE"
mks.enable3d = "FALSE"
checkpoint.vmState = ""
```

対応するサスペンドファイル（.vmss）を削除せずバックアップ名に変更し、通常起動を試みたところXPが起動した。これは未保存のサスペンドセッションを破棄する操作であり、保存されていない作業は失われ得る。仮想ディスク（.vmdk）やスナップショットのファイルを削除しないこと。バックアップを先に作る。どの変更単独で直ったかは切り分けていないため、すべてのVMにこの設定を勧めるものではない。通常機能への影響（VMCIや3D描画など）があり得る。

### 6.2 起動し直すと変換ケーブルが認識されない

XPゲスト内のドライバーは正常だったが、再起動後に通信テストが失敗した。VMwareの「取り外し可能デバイス」で手動接続すると使用できた。従って、少なくともこの時点ではシリアルケーブルの故障ではなかった。

WorkstationのUSB接続先確認ダイアログで個別ルールを記憶させる方法も検討したが、今回の画面では接続先のダイアログやForget Connection Ruleが表示されなかった。

### 6.3 USBのVID/PIDを確認して自動接続設定を追加

ホストPowerShellでVMのディレクトリを指定し、ログを読む（パスは自身の環境に置換）。

```powershell
Select-String -Path 'C:\Virtual Machines\Windows XP Professional\vmware.log' -Pattern 'USB: Found device' | Select-Object -Last 30
```

得られた機器情報（個体識別番号などは省略）:

```text
name:Future\ Devices\ USB\ HS\ SERIAL\ CONVERTER
vid:0403 pid:6015 speed:full family:vendor
```

VID 0403、PID 6015で特定した。VMを完全に終了した状態で、バックアップを作成し、VMXへ次のような設定を追加した（device番号は空いているものを選ぶ）。

```ini
usb.autoConnect.device0 = "vid:0403 pid:6015 autoclean:0"
```

`autoclean:0` は対象が見つからない場合にも設定を消去しない指定。VID/PIDだけで選ぶため、同型のUSB変換器が複数ある場合は競合に注意。追加用の[PowerShellスクリプト](scripts/setup-usb-autoconnect.ps1)は既存ルールの衝突を避けるため確認を促す保守的な設計に変更した。これは今回の対話中のコマンドとは同等の目的だが、改良版スクリプト自体はWindows実機で未試験。

補助スクリプトはVMwareを完全終了してから、ホストのPowerShellでリポジトリのルートから実行する。最初はプレビューのみで、既存ルールがないことを確認してから `-Apply` を加える。既存ルールが別にあれば変更を中止する。

```powershell
.\scripts\setup-usb-autoconnect.ps1 -VmxPath 'C:\Virtual Machines\Windows XP Professional\Windows XP Professional.vmx'
```

```powershell
.\scripts\setup-usb-autoconnect.ps1 -VmxPath 'C:\Virtual Machines\Windows XP Professional\Windows XP Professional.vmx' -Apply
```

[読み取り専用の診断スクリプト](scripts/diagnose-vmware.ps1)も用意した。同じ `-VmxPath` を指定すると関連ログとサービスの状態を確認できる。これらの補助スクリプトは新規作成したもので、Windows実機では未試験である。

### 6.4 それでも自動接続に失敗した

再起動しても認識せず、VMXとログを確認した。

```text
usb.autoConnect.device0 = "vid:0403 pid:6015 autoclean:0"
vmx DICT usb.autoConnect.device0 = "vid:0403 pid:6015 autoclean:0"
vmx USB: Search for USB devices to connect (vid:0403 pid:6015).
vmx USBArbLib: OUT SET_AUTO_CONNECT: Not connected to arbitrator, autoconnect(0) ...
```

設定が読み込まれており、USB管理サービス（VMUSBArbService）との通信が確立されていないことが分かった。サービスが停止していたのか、起動時の接続が間に合わなかったのかは確定できない。

すべてのVMを終了し、**ホスト側の管理者PowerShell**で以下を1行で実行した。

```powershell
Set-Service -Name VMUSBArbService -StartupType Automatic -ErrorAction Stop; Restart-Service -Name VMUSBArbService -ErrorAction Stop; (Get-Service VMUSBArbService).WaitForStatus('Running','00:00:15'); Get-Service VMUSBArbService | Format-Table Name,Status,StartType
```

```text
Name             Status StartType
----             ------ ---------
VMUSBArbService  Running Automatic
```

この後、変換ケーブルを挿したままXPを起動し、手動接続をせずにQV-LINKの通信テストが成功した。Windowsホスト全体の再起動後の継続性や、複数同型アダプターでの挙動はまだ確認していない。

## 7. ファイル形式と実測結果

8枚の同じ撮影画像をCAM、BMP、TIFF、JPEGで一括出力し、合計32ファイルを解析した。すべての展開可能な画像は320×240、RGB。画像のバイナリを保持したままPython/Pillowで比較した。

| 形式 | 1枚目のサイズ | 用途 |
|---|---:|---|
| CAM | 26,456 B | CASIO独自の転送・保存原本 |
| BMP | 230,454 B | 追加の非可逆圧縮を行わない書き出し |
| TIFF | 230,604 B | 同上（今回の出力では非圧縮） |
| JPEG | 17,000 B | 閲覧・共有用。再圧縮による画素差がある |

全8組でBMPとTIFFをRGB変換して比較すると**全画素一致**した。JPEGは全8組で画素差があり、BMPに対する平均絶対誤差は各色約1.85–4.23（8bit、0–255のスケール、画像とチャンネルによる）。これはセンサーデータの比較ではなく、QV-LINKがデコードした書き出し同士を比較した結果である。

[全8枚の測定CSV](data/measurements.csv)および[解析スクリプト](scripts/analyze-images.py)を提供する。写真自体とCAM原本は私的な室内・人物が写っているため公開用パッケージには含めていない。将来、個人情報の問題がない作例で追加検証する予定。

同一の名前（QV70_001など）で4形式を揃えたフォルダーまたはZIPがあれば、Python環境で同じ比較を再実行できる。既存CSVを上書きしない設計である。

```bash
python -m pip install -r requirements.txt
python scripts/analyze-images.py /path/to/exports.zip results.csv
```

### Exifと撮影時刻

- JPEGのExifタグは全8枚で0件（JFIFヘッダーのみ確認）。
- TIFFには解像度、ビット深度、ストリップ位置、72dpiなどの構造用タグが14件あったが、撮影日時・機種名・露出情報はなかった。
- BMPではExifを確認できない。
- CAM先頭4バイトは `07 20 4D 4D`。全8ファイルのヘッダーにASCII文字列 `QV-10 series` があった。Exifの識別子は見つからなかった。独自形式の全フィールドは解読しておらず、文字列から基板やセンサーが同一だとは言えない。
- ZIP内の更新時刻は2027-01-01 19:30:36–19:33:18（ローカル時刻として記録）。形式ごとに順に変化するため書き出し時刻であり、撮影時刻ではない。

Exif標準は1995年に制定された。QVシリーズ初期は独自CAM形式が使われていたため、現代のExif前提の管理がそのまま通用しない。日本語取扱説明書には時計・日時設定の項目が見当たらない。正確な撮影時刻を元画像から復元できるとは確認していない。

保存方針はCAMを変更せず保持し、BMPまたはTIFFを解析用、JPEGを閲覧用とする。ExifTool等で後付けする場合は確認済みのメーカー・機種・日付だけを記録し、出力時刻をDateTimeOriginalに偽装しない。

## 8. 写りの所感

室内の書籍やカレンダー、机、台所を撮影した。暗部の色ノイズ、細い文字の色にじみ、白飛び、輪郭の甘さ、人物の肌が平面的に見える描写が印象的だった。高精細なスマートフォンとは異なる、古いビデオ映像の一コマのような写りがある。

今回の画像はシリアル経由のもので、アナログ映像キャプチャーは介していない。したがって観察された色にじみ・ノイズは少なくともアナログキャプチャーを追加しなくても得られる。ただしセンサー、内部信号処理、光学系、露出、QV-LINKのデコードのどこに各現象の原因があるかは未確定。電池電圧や故障を原因と断定しない。

## 9. 代替手段と今後の実験

- 専用フロッピードライブ FD-10 / FD-10v。説明書pp.82–83では専用接続コード、MS-DOS形式3.5インチ2DD/2HD、CAMのみ対応とされる。普通のUSBフロッピードライブを直接カメラにつなぐ方法ではない。フロッピー経由は未実施。
- 黄色RCAのNTSCコンポジット出力。対応キャプチャー機器で撮影済み写真の再生を取り込める。説明書p.50ではテレビで見ることができるのは撮影済みの画像のみとされるため、動画撮影・ライブ映像の出力機能と混同しない。色滲み等の追加効果は実験予定。
- 現代ホストでの直接転送。libgphoto2のCasioプロトコル資料やWebQVなどの取り組みが存在する。QV-70と今回のアダプターでの互換性は未検証。XP方式以外を排除するものではない。
- 同じ被写体・条件を現代のiPhone、QV-70、DXSIで比較。センサー／露出／画角／アナログ変換とファイル圧縮の影響を別々に評価する。
- 東武ワールドスクウェアのミニチュアを低解像度カメラで撮り、縮尺感がどの程度伝わるか検証する。
- iPhone向け画質再現：公開可能な対照画像、色変換、解像度、露出飽和、色にじみ、ノイズを個別に評価する。単なるフィルターで完全に再現できるとは想定しない。

## 10. 資料・入手先

- [CASIO QV-70（日本語取扱説明書）](https://support.casio.jp/manualfile.php?cid=001002009) — 操作、接続pp.80–83、仕様pp.90–92。
- [CASIO QV-70 Owner's Manual (English)](https://support.casio.com/pdf/001/qv70.pdf)
- [PC Watch：カシオ、光学ファインダ付きの小型デジカメ「QV-70」ほか（1997-08-21）](https://pc.watch.impress.co.jp/docs/article/970821/casio.htm)
- [BUFFALO：BSUSRC07 XP用ドライバー Ver.2.08.24](https://www.buffalo.jp/support/download/detail/?dl_contents_id=62339)
- [QV-Link 2.6 LK-12S（アーカイブ所在）](https://archive.org/details/casioqvlink2.6lk12s1998)
- [Broadcom Community：VM起動時のUSB自動接続・autoclean](https://community.broadcom.com/vmware-cloud-foundation/blogs/jahnin-rajamoni/2026/12/02/automatically-connecting-usb-devices-at-virtual-machine-power-on)
- [Broadcom Community：USB Arbitration Serviceの障害](https://community.broadcom.com/vmware-cloud-foundation/blogs/jahnin-rajamoni/2026/12/04/vmware-usb-arbitration-service-fails-to-start-in-vmware-workstation)
- [英国国立公文書館 PRONOM：Casio QV CAM (fmt/1772)](https://pronom.nationalarchives.gov.uk/fmt/1772)
- [CIPA：Exif 3.0の概要（日本語）](https://www.cipa.jp/std/documents/j/Exif3.0-Overview_J.pdf)
- [libgphoto2：Casioのシリアル通信プロトコル](https://github.com/gphoto/libgphoto2/tree/master/camlibs/casio)
- [QV-100から写真を取り込む Win11対応／WebQV（第三者の実験）](https://darekasan-net.hatenablog.com/entry/2025/03/12/214851)
- [デジカメ Watch：メモリーカード価格改定（2026-01-06）](https://dc.watch.impress.co.jp/docs/news/2075941.html)

この資料は実際の作業ログ、取扱説明書と8枚の画像の実測結果をもとに再構成した。一般化したパスや改良スクリプトは明示し、未検証の方法は実績に含めていない。公開・ライセンスの選択は所有者の判断とする。
