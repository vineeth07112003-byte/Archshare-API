"""
SSMS table/column names used by ArchShare (align queries here).

users: id, username, full_name, email, password_hash, bio, profile_image, role, status, created_at
posts: id, user_id, title, slug, caption, description, category_id, project_type, location, year, area,
       materials, cover_image, views_count, shares_count, status, created_at, updated_at
post_images: id, post_id, image_path, display_order, created_at
comments: id, post_id, user_id, parent_id, content, created_at
likes: id, post_id, user_id, created_at
saves: id, post_id, user_id, created_at
shares: id, post_id, user_id, platform, created_at
follows: id, follower_id, following_id, created_at
categories: id, name, slug, description
notifications: id, user_id, actor_id, type, post_id, is_read, created_at
reports: id, reporter_id, post_id, reason, status, created_at
"""
