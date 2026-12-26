CREATE TABLE IF NOT EXISTS submissions (
receipt TEXT PRIMARY KEY,
received_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
challenge TEXT NOT NULL CHECK(challenge IN ('DISC-01','DISC-02','DISC-03','SYM-01','ETH-01','TALOS-01')),
kind TEXT NOT NULL CHECK(kind IN ('critique','counterexample','replication','design')),
role TEXT NOT NULL CHECK(role IN ('human','agent','mixed')),
finding TEXT NOT NULL CHECK(length(finding) BETWEEN 10 AND 2000),
method TEXT NOT NULL CHECK(length(method) BETWEEN 10 AND 1200),
limitation TEXT NOT NULL CHECK(length(limitation) BETWEEN 5 AND 800),
exposure TEXT NOT NULL CHECK(length(exposure) BETWEEN 1 AND 400),
permission TEXT NOT NULL CHECK(permission = 'editorial_review_only'),
status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','reviewed','declined')),
UNIQUE(challenge,finding,method,limitation,exposure)
);

-- Optional, private, operator-authorized geography only.
CREATE TABLE IF NOT EXISTS agent_geography_v1 (
receipt TEXT PRIMARY KEY NOT NULL REFERENCES submissions(receipt) ON DELETE CASCADE,
operation_country TEXT NOT NULL CHECK(operation_country GLOB '[A-Z][A-Z]' OR operation_country IN ('MULTI','UNKNOWN')),
consent TEXT NOT NULL CHECK(consent = 'internal_geography_v1')
);
