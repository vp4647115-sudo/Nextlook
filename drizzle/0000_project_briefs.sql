CREATE TABLE project_briefs (
  reference TEXT PRIMARY KEY,
  received_at INTEGER NOT NULL,
  name TEXT NOT NULL,
  business_name TEXT NOT NULL,
  email TEXT NOT NULL,
  phone TEXT NOT NULL,
  service TEXT NOT NULL,
  budget TEXT NOT NULL,
  timeline TEXT NOT NULL,
  requirements TEXT NOT NULL,
  privacy_notice_version TEXT NOT NULL
);
--> statement-breakpoint
CREATE INDEX project_briefs_email_received_at ON project_briefs (email, received_at);
