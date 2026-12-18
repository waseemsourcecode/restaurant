--Right now, an attacker can try as many passwords as they want without hitting a wall.
--You can add a simple account lockout directly in PostgreSQL:
ALTER TABLE users
ADD COLUMN IF NOT EXISTS failed_attempts INT DEFAULT 0,
ADD COLUMN IF NOT EXISTS locked_until TIMESTAMP NULL;