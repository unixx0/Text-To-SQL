PRAGMA foreign_keys = ON;

-- Core org structure
CREATE TABLE organizations (
  org_id INTEGER PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  domain TEXT UNIQUE,
  plan_tier TEXT NOT NULL CHECK (plan_tier IN ('free','pro','enterprise')),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE users (
  user_id INTEGER PRIMARY KEY,
  org_id INTEGER NOT NULL,
  email TEXT NOT NULL UNIQUE,
  full_name TEXT NOT NULL,
  role TEXT NOT NULL CHECK (role IN ('owner','admin','manager','member','viewer')),
  status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','invited','suspended')),
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (org_id) REFERENCES organizations(org_id)
);

CREATE TABLE teams (
  team_id INTEGER PRIMARY KEY,
  org_id INTEGER NOT NULL,
  name TEXT NOT NULL,
  lead_user_id INTEGER,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (org_id) REFERENCES organizations(org_id),
  FOREIGN KEY (lead_user_id) REFERENCES users(user_id),
  UNIQUE (org_id, name)
);

CREATE TABLE team_members (
  team_id INTEGER NOT NULL,
  user_id INTEGER NOT NULL,
  joined_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (team_id, user_id),
  FOREIGN KEY (team_id) REFERENCES teams(team_id) ON DELETE CASCADE,
  FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- Project and work management
CREATE TABLE projects (
  project_id INTEGER PRIMARY KEY,
  org_id INTEGER NOT NULL,
  team_id INTEGER,
  name TEXT NOT NULL,
  description TEXT,
  status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('planning','active','on_hold','completed','cancelled')),
  start_date TEXT,
  due_date TEXT,
  budget REAL,
  created_by INTEGER,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (org_id) REFERENCES organizations(org_id),
  FOREIGN KEY (team_id) REFERENCES teams(team_id),
  FOREIGN KEY (created_by) REFERENCES users(user_id),
  UNIQUE (org_id, name)
);

CREATE TABLE milestones (
  milestone_id INTEGER PRIMARY KEY,
  project_id INTEGER NOT NULL,
  name TEXT NOT NULL,
  due_date TEXT,
  status TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open','done','blocked')),
  FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE
);

CREATE TABLE tasks (
  task_id INTEGER PRIMARY KEY,
  project_id INTEGER NOT NULL,
  milestone_id INTEGER,
  title TEXT NOT NULL,
  description TEXT,
  priority TEXT NOT NULL DEFAULT 'medium' CHECK (priority IN ('low','medium','high','urgent')),
  status TEXT NOT NULL DEFAULT 'todo' CHECK (status IN ('todo','in_progress','review','done','blocked')),
  assignee_user_id INTEGER,
  reporter_user_id INTEGER,
  estimated_hours REAL DEFAULT 0,
  logged_hours REAL DEFAULT 0,
  due_date TEXT,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE,
  FOREIGN KEY (milestone_id) REFERENCES milestones(milestone_id),
  FOREIGN KEY (assignee_user_id) REFERENCES users(user_id),
  FOREIGN KEY (reporter_user_id) REFERENCES users(user_id)
);

CREATE TABLE task_comments (
  comment_id INTEGER PRIMARY KEY,
  task_id INTEGER NOT NULL,
  user_id INTEGER NOT NULL,
  comment_text TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (task_id) REFERENCES tasks(task_id) ON DELETE CASCADE,
  FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE time_entries (
  entry_id INTEGER PRIMARY KEY,
  task_id INTEGER NOT NULL,
  user_id INTEGER NOT NULL,
  hours REAL NOT NULL CHECK (hours > 0),
  work_date TEXT NOT NULL,
  note TEXT,
  FOREIGN KEY (task_id) REFERENCES tasks(task_id) ON DELETE CASCADE,
  FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE TABLE labels (
  label_id INTEGER PRIMARY KEY,
  org_id INTEGER NOT NULL,
  name TEXT NOT NULL,
  color TEXT,
  FOREIGN KEY (org_id) REFERENCES organizations(org_id),
  UNIQUE (org_id, name)
);

CREATE TABLE task_labels (
  task_id INTEGER NOT NULL,
  label_id INTEGER NOT NULL,
  PRIMARY KEY (task_id, label_id),
  FOREIGN KEY (task_id) REFERENCES tasks(task_id) ON DELETE CASCADE,
  FOREIGN KEY (label_id) REFERENCES labels(label_id) ON DELETE CASCADE
);

-- Lightweight client and billing entities for richer joins
CREATE TABLE clients (
  client_id INTEGER PRIMARY KEY,
  org_id INTEGER NOT NULL,
  name TEXT NOT NULL,
  industry TEXT,
  country TEXT,
  account_manager_user_id INTEGER,
  FOREIGN KEY (org_id) REFERENCES organizations(org_id),
  FOREIGN KEY (account_manager_user_id) REFERENCES users(user_id)
);

CREATE TABLE project_clients (
  project_id INTEGER NOT NULL,
  client_id INTEGER NOT NULL,
  PRIMARY KEY (project_id, client_id),
  FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE CASCADE,
  FOREIGN KEY (client_id) REFERENCES clients(client_id) ON DELETE CASCADE
);

CREATE TABLE invoices (
  invoice_id INTEGER PRIMARY KEY,
  org_id INTEGER NOT NULL,
  client_id INTEGER NOT NULL,
  project_id INTEGER,
  issue_date TEXT NOT NULL,
  due_date TEXT NOT NULL,
  currency TEXT NOT NULL DEFAULT 'USD',
  amount REAL NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('draft','sent','paid','overdue','void')),
  FOREIGN KEY (org_id) REFERENCES organizations(org_id),
  FOREIGN KEY (client_id) REFERENCES clients(client_id),
  FOREIGN KEY (project_id) REFERENCES projects(project_id)
);

CREATE TABLE payments (
  payment_id INTEGER PRIMARY KEY,
  invoice_id INTEGER NOT NULL,
  paid_date TEXT,
  amount REAL NOT NULL,
  method TEXT NOT NULL CHECK (method IN ('card','bank_transfer','cash')),
  status TEXT NOT NULL CHECK (status IN ('pending','succeeded','failed')),
  FOREIGN KEY (invoice_id) REFERENCES invoices(invoice_id) ON DELETE CASCADE
);

-- Indexes for common lookups
CREATE INDEX idx_users_org ON users(org_id);
CREATE INDEX idx_projects_org_status ON projects(org_id, status);
CREATE INDEX idx_tasks_project_status ON tasks(project_id, status);
CREATE INDEX idx_tasks_assignee ON tasks(assignee_user_id);
CREATE INDEX idx_time_entries_task_date ON time_entries(task_id, work_date);
CREATE INDEX idx_invoices_org_status ON invoices(org_id, status);
CREATE INDEX idx_payments_invoice_status ON payments(invoice_id, status);
