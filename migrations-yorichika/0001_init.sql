-- ヨリチカの先行登録（2026-12-17）。メールは公開・β・予約注文のお知らせだけに使う。
CREATE TABLE IF NOT EXISTS signups (
  email TEXT PRIMARY KEY,          -- 小文字にそろえる
  code TEXT NOT NULL UNIQUE,       -- 相手に送るリンクの印（?p=）
  token TEXT NOT NULL UNIQUE,      -- 配信停止・回答の更新に使う（本人のメールにだけ載せる）
  pair_of TEXT,                    -- 相手のリンクから来たときの相手の code
  iphone TEXT,                     -- both / me / unknown（任意）
  ref TEXT,                        -- 入口（tiktok / ig / threads / x / pair / direct）
  device TEXT,                     -- ios / mobile / desktop
  created_at TEXT NOT NULL,
  unsub_at TEXT
);
CREATE TABLE IF NOT EXISTS views (
  day TEXT NOT NULL, ref TEXT NOT NULL, device TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (day, ref, device)
);
