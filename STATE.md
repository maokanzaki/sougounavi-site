# sougounavi-site 状態メモ（2026-07-06）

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

## 未完了 (次セッションのTODO)
1. ユーザーがv4シートを「リンクを知っている全員(閲覧者)」に設定 → fetch_data.py 疎通確認
2. GitHub: gh CLI未インストール。アカウント確認 → brew install gh → gh auth login → リポ作成/push → Pages有効化
3. config.json の line_cta_url にブルアカ公式LINEのURLを設定
4. カレンダーページ・比較機能は未実装(Phase 2後半)
5. sougounavi.xyz DNS切替 + Manus版リダイレクト(最後)
6. git commit は社内ルールにより人間確認後(自動コミット禁止)

## 検証資産の場所
- 三点突合レポート/CSV: 04_神崎作業用/Claude Code連携用_総合型ナビ改良/
- 監査の scratchpad: /private/tmp/claude-501/.../scratchpad (verdicts/, fulltext/, digests/)
