-- ============================================================
-- 校园墙 · SQLite 建表脚本（DDL）
-- 由 SQLAlchemy ORM 元数据导出，已通过真实执行与字段一致性校验
-- ============================================================
PRAGMA foreign_keys=ON;

CREATE TABLE users (
	id INTEGER NOT NULL, 
	username VARCHAR(32) NOT NULL, 
	nickname VARCHAR(32) NOT NULL, 
	password_hash VARCHAR(255) NOT NULL, 
	email VARCHAR(128), 
	phone VARCHAR(32), 
	role VARCHAR(16) NOT NULL, 
	credit INTEGER NOT NULL, 
	is_banned BOOLEAN NOT NULL, 
	banned_reason VARCHAR(255), 
	avatar VARCHAR(255), 
	last_login_at DATETIME, 
	credit_recovered_at DATETIME, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id)
);
CREATE INDEX ix_users_created_at ON users (created_at);
CREATE UNIQUE INDEX ix_users_email ON users (email);
CREATE INDEX ix_users_is_banned ON users (is_banned);
CREATE UNIQUE INDEX ix_users_phone ON users (phone);
CREATE INDEX ix_users_role ON users (role);
CREATE UNIQUE INDEX ix_users_username ON users (username);

CREATE TABLE verification_codes (
	id INTEGER NOT NULL, 
	purpose VARCHAR(16) NOT NULL, 
	channel VARCHAR(16) NOT NULL, 
	target VARCHAR(128) NOT NULL, 
	code_hash VARCHAR(64) NOT NULL, 
	attempts INTEGER NOT NULL, 
	expires_at DATETIME NOT NULL, 
	consumed_at DATETIME, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id)
);
CREATE INDEX ix_verification_codes_channel ON verification_codes (channel);
CREATE INDEX ix_verification_codes_created_at ON verification_codes (created_at);
CREATE INDEX ix_verification_codes_expires_at ON verification_codes (expires_at);
CREATE INDEX ix_verification_codes_purpose ON verification_codes (purpose);
CREATE INDEX ix_verification_codes_target ON verification_codes (target);

CREATE TABLE credit_logs (
	id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	delta INTEGER NOT NULL, 
	reason VARCHAR(255) NOT NULL, 
	operator_id INTEGER, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE, 
	FOREIGN KEY(operator_id) REFERENCES users (id)
);
CREATE INDEX ix_credit_logs_created_at ON credit_logs (created_at);
CREATE INDEX ix_credit_logs_user_id ON credit_logs (user_id);

CREATE TABLE match_pairs (
	id INTEGER NOT NULL, 
	user_a_id INTEGER NOT NULL, 
	user_b_id INTEGER NOT NULL, 
	score FLOAT NOT NULL, 
	reason TEXT NOT NULL, 
	status VARCHAR(16) NOT NULL, 
	a_agreed BOOLEAN NOT NULL, 
	b_agreed BOOLEAN NOT NULL, 
	revealed_at DATETIME, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_match_pair UNIQUE (user_a_id, user_b_id), 
	FOREIGN KEY(user_a_id) REFERENCES users (id) ON DELETE CASCADE, 
	FOREIGN KEY(user_b_id) REFERENCES users (id) ON DELETE CASCADE
);
CREATE INDEX ix_match_pairs_created_at ON match_pairs (created_at);
CREATE INDEX ix_match_pairs_status ON match_pairs (status);
CREATE INDEX ix_match_pairs_user_a_id ON match_pairs (user_a_id);
CREATE INDEX ix_match_pairs_user_b_id ON match_pairs (user_b_id);

CREATE TABLE match_profiles (
	id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	gender VARCHAR(16) NOT NULL, 
	grade VARCHAR(16) NOT NULL, 
	expect_gender VARCHAR(16) NOT NULL, 
	interests JSON NOT NULL, 
	intro TEXT NOT NULL, 
	contact_enc TEXT NOT NULL, 
	is_active BOOLEAN NOT NULL, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);
CREATE INDEX ix_match_profiles_created_at ON match_profiles (created_at);
CREATE UNIQUE INDEX ix_match_profiles_user_id ON match_profiles (user_id);

CREATE TABLE messages (
	id INTEGER NOT NULL, 
	sender_id INTEGER NOT NULL, 
	receiver_id INTEGER NOT NULL, 
	conv_key VARCHAR(48) NOT NULL, 
	body_enc TEXT NOT NULL, 
	read_at DATETIME, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(sender_id) REFERENCES users (id) ON DELETE CASCADE, 
	FOREIGN KEY(receiver_id) REFERENCES users (id) ON DELETE CASCADE
);
CREATE INDEX ix_messages_conv_key ON messages (conv_key);
CREATE INDEX ix_messages_created_at ON messages (created_at);
CREATE INDEX ix_messages_receiver_id ON messages (receiver_id);
CREATE INDEX ix_messages_sender_id ON messages (sender_id);

CREATE TABLE notifications (
	id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	type VARCHAR(32) NOT NULL, 
	title VARCHAR(120) NOT NULL, 
	body VARCHAR(255) NOT NULL, 
	link VARCHAR(120) NOT NULL, 
	read_at DATETIME, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);
CREATE INDEX ix_notifications_created_at ON notifications (created_at);
CREATE INDEX ix_notifications_read_at ON notifications (read_at);
CREATE INDEX ix_notifications_type ON notifications (type);
CREATE INDEX ix_notifications_user_id ON notifications (user_id);

CREATE TABLE operation_logs (
	id INTEGER NOT NULL, 
	actor_id INTEGER, 
	action VARCHAR(64) NOT NULL, 
	target VARCHAR(64) NOT NULL, 
	detail TEXT NOT NULL, 
	ts FLOAT NOT NULL, 
	prev_hash VARCHAR(64) NOT NULL, 
	curr_hash VARCHAR(64) NOT NULL, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(actor_id) REFERENCES users (id)
);
CREATE INDEX ix_operation_logs_action ON operation_logs (action);
CREATE INDEX ix_operation_logs_actor_id ON operation_logs (actor_id);
CREATE INDEX ix_operation_logs_created_at ON operation_logs (created_at);
CREATE INDEX ix_operation_logs_curr_hash ON operation_logs (curr_hash);

CREATE TABLE posts (
	id INTEGER NOT NULL, 
	author_id INTEGER NOT NULL, 
	section VARCHAR(16) NOT NULL, 
	kind VARCHAR(24) NOT NULL, 
	title VARCHAR(120) NOT NULL, 
	body TEXT NOT NULL, 
	images JSON NOT NULL, 
	tags JSON NOT NULL, 
	is_anonymous BOOLEAN NOT NULL, 
	status VARCHAR(16) NOT NULL, 
	reject_reason VARCHAR(255), 
	risk_level VARCHAR(16) NOT NULL, 
	expires_at DATETIME, 
	view_count INTEGER NOT NULL, 
	like_count INTEGER NOT NULL, 
	favorite_count INTEGER NOT NULL, 
	comment_count INTEGER NOT NULL, 
	hot_score FLOAT NOT NULL, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(author_id) REFERENCES users (id) ON DELETE CASCADE
);
CREATE INDEX ix_posts_author_id ON posts (author_id);
CREATE INDEX ix_posts_created_at ON posts (created_at);
CREATE INDEX ix_posts_expires_at ON posts (expires_at);
CREATE INDEX ix_posts_hot_score ON posts (hot_score);
CREATE INDEX ix_posts_section ON posts (section);
CREATE INDEX ix_posts_status ON posts (status);

CREATE TABLE refresh_tokens (
	id INTEGER NOT NULL, 
	jti VARCHAR(64) NOT NULL, 
	user_id INTEGER NOT NULL, 
	ua_fp VARCHAR(64) NOT NULL, 
	expires_at DATETIME NOT NULL, 
	revoked BOOLEAN NOT NULL, 
	rotated_to VARCHAR(64), 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);
CREATE INDEX ix_refresh_tokens_created_at ON refresh_tokens (created_at);
CREATE UNIQUE INDEX ix_refresh_tokens_jti ON refresh_tokens (jti);
CREATE INDEX ix_refresh_tokens_user_id ON refresh_tokens (user_id);

CREATE TABLE reports (
	id INTEGER NOT NULL, 
	reporter_id INTEGER NOT NULL, 
	target_type VARCHAR(16) NOT NULL, 
	target_id INTEGER NOT NULL, 
	reason TEXT NOT NULL, 
	status VARCHAR(16) NOT NULL, 
	handled_by INTEGER, 
	handle_note TEXT, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(reporter_id) REFERENCES users (id) ON DELETE CASCADE, 
	FOREIGN KEY(handled_by) REFERENCES users (id)
);
CREATE INDEX ix_reports_created_at ON reports (created_at);
CREATE INDEX ix_reports_reporter_id ON reports (reporter_id);
CREATE INDEX ix_reports_status ON reports (status);
CREATE INDEX ix_reports_target_id ON reports (target_id);
CREATE INDEX ix_reports_target_type ON reports (target_type);

CREATE TABLE revoked_tokens (
	id INTEGER NOT NULL, 
	jti VARCHAR(64) NOT NULL, 
	user_id INTEGER NOT NULL, 
	typ VARCHAR(16) NOT NULL, 
	expires_at DATETIME NOT NULL, 
	reason VARCHAR(32) NOT NULL, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);
CREATE INDEX ix_revoked_tokens_created_at ON revoked_tokens (created_at);
CREATE UNIQUE INDEX ix_revoked_tokens_jti ON revoked_tokens (jti);
CREATE INDEX ix_revoked_tokens_user_id ON revoked_tokens (user_id);

CREATE TABLE activities (
	id INTEGER NOT NULL, 
	post_id INTEGER NOT NULL, 
	activity_type VARCHAR(16) NOT NULL, 
	organizer VARCHAR(64) NOT NULL, 
	place VARCHAR(64) NOT NULL, 
	start_at DATETIME, 
	signup_deadline DATETIME, 
	quota INTEGER NOT NULL, 
	signup_count INTEGER NOT NULL, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(post_id) REFERENCES posts (id) ON DELETE CASCADE
);
CREATE INDEX ix_activities_activity_type ON activities (activity_type);
CREATE INDEX ix_activities_created_at ON activities (created_at);
CREATE UNIQUE INDEX ix_activities_post_id ON activities (post_id);
CREATE INDEX ix_activities_signup_deadline ON activities (signup_deadline);

CREATE TABLE activity_signups (
	id INTEGER NOT NULL, 
	activity_post_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	status VARCHAR(16) NOT NULL, 
	note TEXT NOT NULL, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_activity_signup UNIQUE (activity_post_id, user_id), 
	FOREIGN KEY(activity_post_id) REFERENCES posts (id) ON DELETE CASCADE, 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);
CREATE INDEX ix_activity_signups_activity_post_id ON activity_signups (activity_post_id);
CREATE INDEX ix_activity_signups_created_at ON activity_signups (created_at);
CREATE INDEX ix_activity_signups_status ON activity_signups (status);
CREATE INDEX ix_activity_signups_user_id ON activity_signups (user_id);

CREATE TABLE advisor_profiles (
	id INTEGER NOT NULL, 
	post_id INTEGER NOT NULL, 
	college VARCHAR(64) NOT NULL, 
	department VARCHAR(64) NOT NULL, 
	academic_title VARCHAR(32) NOT NULL, 
	research VARCHAR(255) NOT NULL, 
	homepage VARCHAR(255) NOT NULL, 
	review_count INTEGER NOT NULL, 
	score_guidance FLOAT NOT NULL, 
	score_relation FLOAT NOT NULL, 
	score_support FLOAT NOT NULL, 
	score_career FLOAT NOT NULL, 
	score_overall FLOAT NOT NULL, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(post_id) REFERENCES posts (id) ON DELETE CASCADE
);
CREATE INDEX ix_advisor_profiles_college ON advisor_profiles (college);
CREATE INDEX ix_advisor_profiles_created_at ON advisor_profiles (created_at);
CREATE UNIQUE INDEX ix_advisor_profiles_post_id ON advisor_profiles (post_id);
CREATE INDEX ix_advisor_profiles_score_overall ON advisor_profiles (score_overall);

CREATE TABLE advisor_reviews (
	id INTEGER NOT NULL, 
	post_id INTEGER NOT NULL, 
	author_id INTEGER NOT NULL, 
	rating_guidance INTEGER NOT NULL, 
	rating_relation INTEGER NOT NULL, 
	rating_support INTEGER NOT NULL, 
	rating_career INTEGER NOT NULL, 
	score_overall FLOAT NOT NULL, 
	content TEXT NOT NULL, 
	tags JSON NOT NULL, 
	stage VARCHAR(16) NOT NULL, 
	grad_year VARCHAR(16) NOT NULL, 
	status VARCHAR(16) NOT NULL, 
	reject_reason VARCHAR(255), 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_advisor_reviewer UNIQUE (post_id, author_id), 
	FOREIGN KEY(post_id) REFERENCES posts (id) ON DELETE CASCADE, 
	FOREIGN KEY(author_id) REFERENCES users (id) ON DELETE CASCADE
);
CREATE INDEX ix_advisor_reviews_author_id ON advisor_reviews (author_id);
CREATE INDEX ix_advisor_reviews_created_at ON advisor_reviews (created_at);
CREATE INDEX ix_advisor_reviews_post_id ON advisor_reviews (post_id);
CREATE INDEX ix_advisor_reviews_status ON advisor_reviews (status);

CREATE TABLE carpool_signups (
	id INTEGER NOT NULL, 
	carpool_post_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	seats INTEGER NOT NULL, 
	status VARCHAR(16) NOT NULL, 
	note TEXT NOT NULL, 
	contact_enc TEXT NOT NULL, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_carpool_signup UNIQUE (carpool_post_id, user_id), 
	FOREIGN KEY(carpool_post_id) REFERENCES posts (id) ON DELETE CASCADE, 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);
CREATE INDEX ix_carpool_signups_carpool_post_id ON carpool_signups (carpool_post_id);
CREATE INDEX ix_carpool_signups_created_at ON carpool_signups (created_at);
CREATE INDEX ix_carpool_signups_status ON carpool_signups (status);
CREATE INDEX ix_carpool_signups_user_id ON carpool_signups (user_id);

CREATE TABLE carpools (
	id INTEGER NOT NULL, 
	post_id INTEGER NOT NULL, 
	direction VARCHAR(16) NOT NULL, 
	origin VARCHAR(64) NOT NULL, 
	destination VARCHAR(64) NOT NULL, 
	depart_at DATETIME, 
	deadline DATETIME, 
	seats_total INTEGER NOT NULL, 
	seats_taken INTEGER NOT NULL, 
	price_per_person FLOAT NOT NULL, 
	vehicle VARCHAR(32) NOT NULL, 
	contact_enc TEXT NOT NULL, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(post_id) REFERENCES posts (id) ON DELETE CASCADE
);
CREATE INDEX ix_carpools_created_at ON carpools (created_at);
CREATE INDEX ix_carpools_deadline ON carpools (deadline);
CREATE INDEX ix_carpools_direction ON carpools (direction);
CREATE UNIQUE INDEX ix_carpools_post_id ON carpools (post_id);

CREATE TABLE comments (
	id INTEGER NOT NULL, 
	post_id INTEGER NOT NULL, 
	author_id INTEGER NOT NULL, 
	parent_id INTEGER, 
	body TEXT NOT NULL, 
	is_anonymous BOOLEAN NOT NULL, 
	status VARCHAR(16) NOT NULL, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(post_id) REFERENCES posts (id) ON DELETE CASCADE, 
	FOREIGN KEY(author_id) REFERENCES users (id) ON DELETE CASCADE, 
	FOREIGN KEY(parent_id) REFERENCES comments (id)
);
CREATE INDEX ix_comments_author_id ON comments (author_id);
CREATE INDEX ix_comments_created_at ON comments (created_at);
CREATE INDEX ix_comments_post_id ON comments (post_id);
CREATE INDEX ix_comments_status ON comments (status);

CREATE TABLE lost_items (
	id INTEGER NOT NULL, 
	post_id INTEGER NOT NULL, 
	lost_type VARCHAR(16) NOT NULL, 
	item_name VARCHAR(64) NOT NULL, 
	happened_at DATETIME, 
	place VARCHAR(64) NOT NULL, 
	expires_at DATETIME, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(post_id) REFERENCES posts (id) ON DELETE CASCADE
);
CREATE INDEX ix_lost_items_created_at ON lost_items (created_at);
CREATE INDEX ix_lost_items_expires_at ON lost_items (expires_at);
CREATE INDEX ix_lost_items_lost_type ON lost_items (lost_type);
CREATE UNIQUE INDEX ix_lost_items_post_id ON lost_items (post_id);

CREATE TABLE reactions (
	id INTEGER NOT NULL, 
	post_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	type VARCHAR(16) NOT NULL, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_reaction UNIQUE (post_id, user_id, type), 
	FOREIGN KEY(post_id) REFERENCES posts (id) ON DELETE CASCADE, 
	FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE
);
CREATE INDEX ix_reactions_created_at ON reactions (created_at);
CREATE INDEX ix_reactions_post_id ON reactions (post_id);
CREATE INDEX ix_reactions_type ON reactions (type);
CREATE INDEX ix_reactions_user_id ON reactions (user_id);

CREATE TABLE trade_items (
	id INTEGER NOT NULL, 
	post_id INTEGER NOT NULL, 
	trade_type VARCHAR(16) NOT NULL, 
	price FLOAT, 
	condition VARCHAR(32) NOT NULL, 
	location VARCHAR(64) NOT NULL, 
	status VARCHAR(16) NOT NULL, 
	deadline DATETIME, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(post_id) REFERENCES posts (id) ON DELETE CASCADE
);
CREATE INDEX ix_trade_items_created_at ON trade_items (created_at);
CREATE UNIQUE INDEX ix_trade_items_post_id ON trade_items (post_id);
CREATE INDEX ix_trade_items_status ON trade_items (status);
CREATE INDEX ix_trade_items_trade_type ON trade_items (trade_type);

CREATE TABLE view_logs (
	id INTEGER NOT NULL, 
	post_id INTEGER NOT NULL, 
	user_id INTEGER, 
	ip_hash VARCHAR(64) NOT NULL, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(post_id) REFERENCES posts (id) ON DELETE CASCADE, 
	FOREIGN KEY(user_id) REFERENCES users (id)
);
CREATE INDEX ix_view_logs_created_at ON view_logs (created_at);
CREATE INDEX ix_view_logs_post_id ON view_logs (post_id);

CREATE TABLE trade_deals (
	id INTEGER NOT NULL, 
	item_id INTEGER NOT NULL, 
	post_id INTEGER NOT NULL, 
	buyer_id INTEGER NOT NULL, 
	seller_id INTEGER NOT NULL, 
	status VARCHAR(16) NOT NULL, 
	agree_at DATETIME, 
	complete_at DATETIME, 
	handoff_code_hmac VARCHAR(128), 
	handoff_ticket VARCHAR(128), 
	code_verified BOOLEAN NOT NULL, 
	note TEXT NOT NULL, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(item_id) REFERENCES trade_items (id) ON DELETE CASCADE, 
	FOREIGN KEY(post_id) REFERENCES posts (id) ON DELETE CASCADE, 
	FOREIGN KEY(buyer_id) REFERENCES users (id), 
	FOREIGN KEY(seller_id) REFERENCES users (id)
);
CREATE INDEX ix_trade_deals_buyer_id ON trade_deals (buyer_id);
CREATE INDEX ix_trade_deals_created_at ON trade_deals (created_at);
CREATE INDEX ix_trade_deals_item_id ON trade_deals (item_id);
CREATE INDEX ix_trade_deals_post_id ON trade_deals (post_id);
CREATE INDEX ix_trade_deals_seller_id ON trade_deals (seller_id);
CREATE INDEX ix_trade_deals_status ON trade_deals (status);

CREATE TABLE trade_reviews (
	id INTEGER NOT NULL, 
	deal_id INTEGER NOT NULL, 
	from_user_id INTEGER NOT NULL, 
	to_user_id INTEGER NOT NULL, 
	rating INTEGER NOT NULL, 
	comment VARCHAR(255) NOT NULL, 
	created_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	updated_at DATETIME DEFAULT CURRENT_TIMESTAMP NOT NULL, 
	PRIMARY KEY (id), 
	CONSTRAINT uq_deal_reviewer UNIQUE (deal_id, from_user_id), 
	FOREIGN KEY(deal_id) REFERENCES trade_deals (id) ON DELETE CASCADE, 
	FOREIGN KEY(from_user_id) REFERENCES users (id) ON DELETE CASCADE, 
	FOREIGN KEY(to_user_id) REFERENCES users (id) ON DELETE CASCADE
);
CREATE INDEX ix_trade_reviews_created_at ON trade_reviews (created_at);
CREATE INDEX ix_trade_reviews_deal_id ON trade_reviews (deal_id);
CREATE INDEX ix_trade_reviews_from_user_id ON trade_reviews (from_user_id);
CREATE INDEX ix_trade_reviews_to_user_id ON trade_reviews (to_user_id);
