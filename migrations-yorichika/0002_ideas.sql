-- ヨリチカへのご意見・機能の要望（2026-12-18）。受け取ってから2年で消す（プライバシーポリシー 2-76）。
CREATE TABLE IF NOT EXISTS ideas (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at TEXT NOT NULL,
  source TEXT NOT NULL,            -- web / app
  app_version TEXT,                -- アプリから送ったときだけ
  token TEXT,                      -- 先行登録のあとにページから送ったときの登録の印
  text TEXT NOT NULL
);
