# sougounavi-site 状態メモ（2026-07-06 公開済み）

## 公開URL
https://maokanzaki.github.io/sougounavi-site/ （GitHub Pages・repo: maokanzaki/sougounavi-site・公開はユーザー承認済み）

## これは何
総合型選抜ナビのリニューアル版。Googleシート(データ管理v4)を唯一のデータ源とする静的サイト。
旧サイト: https://sougounavi-ihihigqe.manus.space/ (Manus製・データ管理v3参照・触らない)

## データフロー
データ管理v4 (Sheets, ID=1Kvjp9w_FpmD9OqC1iA-cFZ3Ipji1fFL3, mao.kanzaki.00所有)
→ scripts/fetch_data.py (gviz CSV) → data/*.csv → scripts/build.py → site/

## 決定事項
- ホスティング: GitHub Pages + Actions(週次月曜6時JST再ビルド) / 独自ドメイン sougounavi.xyz を後で接続
- デザイン: リッチ版エディトリアル調(游明朝見出し+ネイビー#17365D+左縦バー+細罫線+絵文字なし)
- CTA: LINE登録 (config.json の line_cta_url が空の間は非表示)
- 信頼度バッジ: A=確認済2027 / B=確認済2026 / C=未検証(グレー表示・注意書き)
- 指定校推薦は掲載対象外

## 完了済み
- v4シート共有設定→fetch疎通OK / gh認証(maokanzaki) / リポ作成・push / Pages有効化・デプロイ成功(2026-07-06)

## 未完了 (次セッションのTODO)
1. config.json の line_cta_url にブルアカ公式LINEのURLを設定(現状CTA非表示)
2. カレンダーページ・比較機能は未実装(Phase 2後半)
3. sougounavi.xyz DNS切替(CNAME→maokanzaki.github.io + リポにCNAMEファイル/カスタムドメイン設定) + Manus版リダイレクト
4. 信頼度C=119行の再収集(8月に2027年度要項が出揃うタイミングで再クロール)
5. コミットは都度人間確認(自動コミット禁止・社内ルール)

## 検証資産の場所
- 三点突合レポート/CSV: 04_神崎作業用/Claude Code連携用_総合型ナビ改良/
- 監査の scratchpad: /private/tmp/claude-501/.../scratchpad (verdicts/, fulltext/, digests/)
