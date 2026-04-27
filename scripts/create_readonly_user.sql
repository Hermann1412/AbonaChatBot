-- ================================================================
-- Run this ONCE in MySQL Workbench, while connected as root.
-- It creates a dedicated user the AI bot will use.
-- The user gets SELECT-only access to abona_shop. No INSERT, UPDATE,
-- DELETE, DROP, or anything else.
-- ================================================================

-- Pick any password here and put the SAME value in bot/.env (DB_PASSWORD).
SET @bot_password = 'aiBot_readonly_2026';

-- Create the user (drop first so this script is re-runnable).
DROP USER IF EXISTS 'aibot_readonly'@'localhost';
CREATE USER 'aibot_readonly'@'localhost' IDENTIFIED BY 'aiBot_readonly_2026';

-- Grant ONLY read access to abona_shop. Nothing else.
GRANT SELECT ON abona_shop.* TO 'aibot_readonly'@'localhost';

-- Apply changes immediately.
FLUSH PRIVILEGES;

-- Verify the grants — should show ONLY 'GRANT SELECT ON abona_shop.*'.
SHOW GRANTS FOR 'aibot_readonly'@'localhost';
