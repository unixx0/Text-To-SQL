PRAGMA foreign_keys = ON;

INSERT INTO organizations (org_id, name, domain, plan_tier) VALUES
  (1, 'NovaStack', 'novastack.io', 'enterprise'),
  (2, 'PixelForge', 'pixelforge.dev', 'pro');

INSERT INTO users (user_id, org_id, email, full_name, role, status) VALUES
  (1, 1, 'owner@novastack.io', 'Ariana Holt', 'owner', 'active'),
  (2, 1, 'admin@novastack.io', 'Marcus Chen', 'admin', 'active'),
  (3, 1, 'manager@novastack.io', 'Priya Nair', 'manager', 'active'),
  (4, 1, 'dev1@novastack.io', 'Ethan Park', 'member', 'active'),
  (5, 1, 'qa@novastack.io', 'Nina Flores', 'member', 'active'),
  (6, 2, 'owner@pixelforge.dev', 'Luca Weber', 'owner', 'active'),
  (7, 2, 'pm@pixelforge.dev', 'Sara Klein', 'manager', 'active'),
  (8, 2, 'dev@pixelforge.dev', 'Jonas Meyer', 'member', 'active');

INSERT INTO teams (team_id, org_id, name, lead_user_id) VALUES
  (1, 1, 'Platform', 3),
  (2, 1, 'Quality', 5),
  (3, 2, 'Delivery', 7);

INSERT INTO team_members (team_id, user_id) VALUES
  (1, 3), (1, 4),
  (2, 5),
  (3, 7), (3, 8);

INSERT INTO projects (project_id, org_id, team_id, name, description, status, start_date, due_date, budget, created_by) VALUES
  (1, 1, 1, 'Customer Portal Revamp', 'Redesign customer portal UX and backend APIs', 'active', '2026-01-10', '2026-05-30', 120000, 2),
  (2, 1, 2, 'Automated QA Rollout', 'Expand test coverage and CI quality gates', 'planning', '2026-02-01', '2026-06-15', 60000, 3),
  (3, 2, 3, 'Mobile App v2', 'Second major release of mobile app', 'active', '2026-01-20', '2026-07-01', 95000, 6);

INSERT INTO milestones (milestone_id, project_id, name, due_date, status) VALUES
  (1, 1, 'MVP API Complete', '2026-03-01', 'open'),
  (2, 1, 'UI Beta', '2026-04-01', 'open'),
  (3, 3, 'Public Beta', '2026-04-20', 'open');

INSERT INTO tasks (task_id, project_id, milestone_id, title, description, priority, status, assignee_user_id, reporter_user_id, estimated_hours, logged_hours, due_date) VALUES
  (1, 1, 1, 'Design auth flow', 'Draft and finalize SSO + MFA flow', 'high', 'done', 4, 3, 18, 20, '2026-02-10'),
  (2, 1, 1, 'Implement token refresh', 'Backend endpoint and cache strategy', 'urgent', 'in_progress', 4, 3, 24, 10, '2026-03-05'),
  (3, 1, 2, 'Build dashboard widgets', 'Frontend components for metrics', 'medium', 'todo', 4, 2, 30, 0, '2026-03-20'),
  (4, 2, NULL, 'Set up Playwright suite', 'End-to-end smoke tests', 'high', 'in_progress', 5, 3, 20, 8, '2026-03-15'),
  (5, 3, 3, 'Refactor push notifications', 'Improve queue reliability', 'high', 'review', 8, 7, 16, 14, '2026-03-08'),
  (6, 3, 3, 'Offline sync support', 'Sync conflict resolution strategy', 'urgent', 'blocked', 8, 7, 28, 6, '2026-03-25');

INSERT INTO task_comments (comment_id, task_id, user_id, comment_text, created_at) VALUES
  (1, 2, 3, 'Please add fallback for expired refresh tokens.', '2026-02-19 09:00:00'),
  (2, 2, 4, 'Implemented fallback, pending review.', '2026-02-20 16:30:00'),
  (3, 6, 7, 'Blocked by API contract from backend team.', '2026-02-21 11:10:00');

INSERT INTO time_entries (entry_id, task_id, user_id, hours, work_date, note) VALUES
  (1, 1, 4, 6.5, '2026-02-01', 'Initial auth sequence diagrams'),
  (2, 1, 4, 7.0, '2026-02-03', 'SSO implementation'),
  (3, 2, 4, 5.0, '2026-02-18', 'Refresh token endpoint'),
  (4, 4, 5, 4.0, '2026-02-16', 'Playwright setup and fixtures'),
  (5, 5, 8, 6.0, '2026-02-14', 'Queue worker refactor'),
  (6, 6, 8, 3.5, '2026-02-20', 'Conflict resolution research');

INSERT INTO labels (label_id, org_id, name, color) VALUES
  (1, 1, 'backend', '#2563eb'),
  (2, 1, 'frontend', '#16a34a'),
  (3, 1, 'qa', '#f59e0b'),
  (4, 2, 'mobile', '#8b5cf6'),
  (5, 2, 'infra', '#ef4444');

INSERT INTO task_labels (task_id, label_id) VALUES
  (1, 1),
  (2, 1),
  (3, 2),
  (4, 3),
  (5, 4),
  (6, 4), (6, 5);

INSERT INTO clients (client_id, org_id, name, industry, country, account_manager_user_id) VALUES
  (1, 1, 'Northwind Retail', 'Retail', 'USA', 3),
  (2, 1, 'Helios Health', 'Healthcare', 'Canada', 2),
  (3, 2, 'Atlas Mobility', 'Transportation', 'Germany', 7);

INSERT INTO project_clients (project_id, client_id) VALUES
  (1, 1),
  (2, 2),
  (3, 3);

INSERT INTO invoices (invoice_id, org_id, client_id, project_id, issue_date, due_date, currency, amount, status) VALUES
  (1, 1, 1, 1, '2026-02-01', '2026-02-15', 'USD', 18000, 'paid'),
  (2, 1, 2, 2, '2026-02-10', '2026-02-24', 'USD', 9500, 'sent'),
  (3, 2, 3, 3, '2026-02-05', '2026-02-20', 'EUR', 14000, 'overdue');

INSERT INTO payments (payment_id, invoice_id, paid_date, amount, method, status) VALUES
  (1, 1, '2026-02-12', 18000, 'bank_transfer', 'succeeded'),
  (2, 2, NULL, 9500, 'card', 'pending'),
  (3, 3, NULL, 14000, 'bank_transfer', 'failed');
