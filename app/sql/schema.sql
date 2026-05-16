-- ============================================================
-- ArchiShare — PostgreSQL Schema for Supabase
-- Run this in: Supabase Dashboard → SQL Editor
-- ============================================================


-- USERS
CREATE TABLE users (
    id                  SERIAL PRIMARY KEY,
    username            VARCHAR(50)  NOT NULL UNIQUE,
    full_name           VARCHAR(100) NOT NULL,
    email               VARCHAR(150) NOT NULL UNIQUE,
    password_hash       VARCHAR(255) NOT NULL,
    bio                 VARCHAR(500),
    profile_image_url   VARCHAR(500),
    role                VARCHAR(20)  NOT NULL DEFAULT 'user',    -- user | admin
    status              VARCHAR(20)  NOT NULL DEFAULT 'active',  -- active | suspended | banned
    reset_token         VARCHAR(255),
    reset_token_expiry  TIMESTAMPTZ,
    created_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ
);


-- CATEGORIES
CREATE TABLE categories (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(100) NOT NULL UNIQUE,
    slug        VARCHAR(100) NOT NULL UNIQUE,
    description VARCHAR(500),
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);


-- POSTS
CREATE TABLE posts (
    id              SERIAL PRIMARY KEY,
    user_id         INT          NOT NULL,
    category_id     INT,
    title           VARCHAR(200) NOT NULL,
    slug            VARCHAR(250) NOT NULL UNIQUE,
    caption         VARCHAR(300),
    description     TEXT,
    project_type    VARCHAR(100),
    location        VARCHAR(200),
    year            INT,
    area            NUMERIC(10,2),
    materials       VARCHAR(500),
    cover_image_url VARCHAR(500) NOT NULL,
    views_count     INT          NOT NULL DEFAULT 0,
    shares_count    INT          NOT NULL DEFAULT 0,
    status          VARCHAR(20)  NOT NULL DEFAULT 'published',  -- published | draft | removed
    created_at      TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ,

    CONSTRAINT fk_posts_user     FOREIGN KEY (user_id)     REFERENCES users(id),
    CONSTRAINT fk_posts_category FOREIGN KEY (category_id) REFERENCES categories(id)
);


-- POST IMAGES
CREATE TABLE post_images (
    id            SERIAL PRIMARY KEY,
    post_id       INT          NOT NULL,
    image_url     VARCHAR(500) NOT NULL,
    description   TEXT,
    display_order INT          NOT NULL DEFAULT 0,
    created_at    TIMESTAMPTZ  NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_post_images_post FOREIGN KEY (post_id) REFERENCES posts(id) ON DELETE CASCADE
);


-- COMMENTS
CREATE TABLE comments (
    id         SERIAL PRIMARY KEY,
    post_id    INT           NOT NULL,
    user_id    INT           NOT NULL,
    parent_id  INT,                      -- NULL = top level, INT = reply
    content    VARCHAR(1000) NOT NULL,
    created_at TIMESTAMPTZ   NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_comments_post   FOREIGN KEY (post_id)   REFERENCES posts(id)    ON DELETE CASCADE,
    CONSTRAINT fk_comments_user   FOREIGN KEY (user_id)   REFERENCES users(id),
    CONSTRAINT fk_comments_parent FOREIGN KEY (parent_id) REFERENCES comments(id) ON DELETE CASCADE
);


-- LIKES
CREATE TABLE likes (
    id         SERIAL PRIMARY KEY,
    post_id    INT         NOT NULL,
    user_id    INT         NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_likes_post FOREIGN KEY (post_id) REFERENCES posts(id) ON DELETE CASCADE,
    CONSTRAINT fk_likes_user FOREIGN KEY (user_id) REFERENCES users(id),
    CONSTRAINT uq_likes      UNIQUE (post_id, user_id)
);


-- SAVES
CREATE TABLE saves (
    id         SERIAL PRIMARY KEY,
    post_id    INT         NOT NULL,
    user_id    INT         NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_saves_post FOREIGN KEY (post_id) REFERENCES posts(id) ON DELETE CASCADE,
    CONSTRAINT fk_saves_user FOREIGN KEY (user_id) REFERENCES users(id),
    CONSTRAINT uq_saves      UNIQUE (post_id, user_id)
);


-- SHARES
CREATE TABLE shares (
    id         SERIAL PRIMARY KEY,
    post_id    INT         NOT NULL,
    user_id    INT         NOT NULL,
    platform   VARCHAR(50),             -- twitter | linkedin | copy | whatsapp
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_shares_post FOREIGN KEY (post_id) REFERENCES posts(id) ON DELETE CASCADE,
    CONSTRAINT fk_shares_user FOREIGN KEY (user_id) REFERENCES users(id)
);


-- FOLLOWS
CREATE TABLE follows (
    id           SERIAL PRIMARY KEY,
    follower_id  INT         NOT NULL,
    following_id INT         NOT NULL,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_follows_follower  FOREIGN KEY (follower_id)  REFERENCES users(id),
    CONSTRAINT fk_follows_following FOREIGN KEY (following_id) REFERENCES users(id),
    CONSTRAINT uq_follows           UNIQUE (follower_id, following_id),
    CONSTRAINT chk_no_self_follow   CHECK (follower_id <> following_id)
);


-- NOTIFICATIONS
CREATE TABLE notifications (
    id         SERIAL PRIMARY KEY,
    user_id    INT         NOT NULL,
    actor_id   INT         NOT NULL,
    type       VARCHAR(50) NOT NULL,  -- like | comment | reply | follow | admin
    post_id    INT,                   -- NULL for follow notifications
    is_read    BOOLEAN     NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),

    CONSTRAINT fk_notif_user  FOREIGN KEY (user_id)  REFERENCES users(id),
    CONSTRAINT fk_notif_actor FOREIGN KEY (actor_id) REFERENCES users(id),
    CONSTRAINT fk_notif_post  FOREIGN KEY (post_id)  REFERENCES posts(id) ON DELETE CASCADE
);


-- REPORTS
CREATE TABLE reports (
    id          SERIAL PRIMARY KEY,
    reporter_id INT          NOT NULL,
    post_id     INT          NOT NULL,
    reason      VARCHAR(500) NOT NULL,
    status      VARCHAR(20)  NOT NULL DEFAULT 'pending',  -- pending | resolved | dismissed
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ,

    CONSTRAINT fk_reports_reporter FOREIGN KEY (reporter_id) REFERENCES users(id),
    CONSTRAINT fk_reports_post     FOREIGN KEY (post_id)     REFERENCES posts(id) ON DELETE CASCADE
);


-- TAGS
CREATE TABLE tags (
    id         SERIAL PRIMARY KEY,
    name       VARCHAR(100) NOT NULL UNIQUE,
    slug       VARCHAR(100) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

CREATE TABLE post_tags (
    post_id INT NOT NULL,
    tag_id  INT NOT NULL,

    CONSTRAINT pk_post_tags      PRIMARY KEY (post_id, tag_id),
    CONSTRAINT fk_post_tags_post FOREIGN KEY (post_id) REFERENCES posts(id) ON DELETE CASCADE,
    CONSTRAINT fk_post_tags_tag  FOREIGN KEY (tag_id)  REFERENCES tags(id)  ON DELETE CASCADE
);


-- TOKEN BLACKLIST
CREATE TABLE token_blacklist (
    id         SERIAL PRIMARY KEY,
    token      TEXT        NOT NULL,
    expired_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);


-- ============================================================
-- INDEXES
-- ============================================================

CREATE INDEX idx_users_email    ON users(email);
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_status   ON users(status);

CREATE INDEX idx_posts_user_id    ON posts(user_id);
CREATE INDEX idx_posts_category   ON posts(category_id);
CREATE INDEX idx_posts_slug       ON posts(slug);
CREATE INDEX idx_posts_status     ON posts(status);
CREATE INDEX idx_posts_created_at ON posts(created_at DESC);
CREATE INDEX idx_posts_views      ON posts(views_count DESC);

CREATE INDEX idx_post_images_post_id ON post_images(post_id);

CREATE INDEX idx_comments_post_id   ON comments(post_id);
CREATE INDEX idx_comments_user_id   ON comments(user_id);
CREATE INDEX idx_comments_parent_id ON comments(parent_id);

CREATE INDEX idx_likes_post_id ON likes(post_id);
CREATE INDEX idx_likes_user_id ON likes(user_id);

CREATE INDEX idx_saves_user_id ON saves(user_id);
CREATE INDEX idx_saves_post_id ON saves(post_id);

CREATE INDEX idx_follows_follower_id  ON follows(follower_id);
CREATE INDEX idx_follows_following_id ON follows(following_id);

CREATE INDEX idx_notifications_user_id ON notifications(user_id);
CREATE INDEX idx_notifications_is_read ON notifications(is_read);
CREATE INDEX idx_notifications_created ON notifications(created_at DESC);

CREATE INDEX idx_reports_status  ON reports(status);
CREATE INDEX idx_reports_post_id ON reports(post_id);

CREATE INDEX idx_post_tags_post_id ON post_tags(post_id);
CREATE INDEX idx_post_tags_tag_id  ON post_tags(tag_id);


-- ============================================================
-- SEED DATA
-- ============================================================

INSERT INTO categories (name, slug, description) VALUES
('Residential',  'residential',  'Houses, villas, apartments and living spaces'),
('Commercial',   'commercial',   'Offices, retail spaces and business buildings'),
('Cultural',     'cultural',     'Museums, galleries, theatres and cultural centers'),
('Educational',  'educational',  'Schools, universities and learning spaces'),
('Public',       'public',       'Parks, plazas, civic infrastructure'),
('Hospitality',  'hospitality',  'Hotels, resorts and restaurants'),
('Industrial',   'industrial',   'Factories, warehouses and industrial spaces'),
('Urban Design', 'urban-design', 'City planning, masterplans and urban spaces'),
('Interior',     'interior',     'Interior architecture and design'),
('Landscape',    'landscape',    'Landscape and outdoor architectural design');

INSERT INTO tags (name, slug) VALUES
('Minimalist',     'minimalist'),
('Brutalist',      'brutalist'),
('Contemporary',   'contemporary'),
('Sustainable',    'sustainable'),
('Parametric',     'parametric'),
('Adaptive Reuse', 'adaptive-reuse'),
('Glass & Steel',  'glass-and-steel'),
('Vernacular',     'vernacular'),
('Biophilic',      'biophilic'),
('Modular',        'modular');

-- Admin user — replace the password_hash with a real bcrypt hash before inserting
INSERT INTO users (username, full_name, email, password_hash, role, status) VALUES
('admin', 'ArchiShare Admin', 'admin@archishare.com', '$2b$12$placeholder_replace_me', 'admin', 'active');
