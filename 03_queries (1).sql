
-- A1: See all users
SELECT *
FROM   Users;

-- A2: See all movies
SELECT *
FROM   Movies;

-- A3: See all scenes for Movie 1 (Neon Escape)
SELECT scene_id,
       scene_name,
       is_ending
FROM   Story_Nodes
WHERE  movie_id = 1
ORDER  BY scene_id;

-- A4: See only the ending scenes
SELECT scene_id,
       scene_name,
       scene_text
FROM   Story_Nodes
WHERE  is_ending = 'Y';

-- A5: See all choices and which scene they go to
SELECT choice_id,
       scene_id,
       choice_text,
       next_scene_id
FROM   Choices
ORDER  BY scene_id, choice_id;

-- A6: See all three endings with their moral lessons
SELECT e.ending_title,
       e.ending_type,
       e.moral_lesson
FROM   Endings e;


-- ════════════════════════════════════════════════════════════════
--   SECTION B  :  JOIN QUERIES
--   (Combine data from multiple tables)
-- ════════════════════════════════════════════════════════════════

-- B1: Show every scene with its movie title
SELECT m.title          AS movie_title,
       sn.scene_id,
       sn.scene_name,
       sn.is_ending
FROM   Story_Nodes sn
JOIN   Movies      m   ON sn.movie_id = m.movie_id
ORDER  BY m.movie_id, sn.scene_id;


-- B2: Show every choice with its scene name AND the name of the next scene
SELECT c.choice_id,
       sn_from.scene_name    AS current_scene,
       c.choice_text         AS player_choice,
       sn_to.scene_name      AS leads_to_scene
FROM   Choices     c
JOIN   Story_Nodes sn_from ON c.scene_id      = sn_from.scene_id
JOIN   Story_Nodes sn_to   ON c.next_scene_id = sn_to.scene_id
ORDER  BY c.scene_id, c.choice_id;


-- B3: Show all user progress with username, movie title, and scene name
SELECT u.username,
       m.title           AS movie,
       sn.scene_name     AS current_scene,
       up.choice_made,
       up.is_completed,
       up.visited_at
FROM   User_Progress up
JOIN   Users         u   ON up.user_id  = u.user_id
JOIN   Movies        m   ON up.movie_id = m.movie_id
JOIN   Story_Nodes   sn  ON up.scene_id = sn.scene_id
ORDER  BY u.username, up.visited_at;


-- B4: Show users who COMPLETED the story (reached an ending)
--     and which ending they got
SELECT u.username,
       sn.scene_name    AS ending_reached,
       e.ending_type,
       e.moral_lesson,
       up.visited_at    AS completed_at
FROM   User_Progress up
JOIN   Users         u   ON up.user_id  = u.user_id
JOIN   Story_Nodes   sn  ON up.scene_id = sn.scene_id
JOIN   Endings       e   ON sn.scene_id = e.scene_id
WHERE  up.is_completed = 'Y'
ORDER  BY up.visited_at;


-- B5: Full story map — every scene with both choices shown side by side
SELECT sn.scene_id,
       sn.scene_name,
       MAX(CASE WHEN c.choice_id IN (1,3,5,7,9,11)  THEN c.choice_text END) AS choice_1,
       MAX(CASE WHEN c.choice_id IN (1,3,5,7,9,11)  THEN c.next_scene_id END) AS goes_to_1,
       MAX(CASE WHEN c.choice_id IN (2,4,6,8,10,12) THEN c.choice_text END) AS choice_2,
       MAX(CASE WHEN c.choice_id IN (2,4,6,8,10,12) THEN c.next_scene_id END) AS goes_to_2
FROM   Story_Nodes sn
LEFT JOIN Choices  c  ON sn.scene_id = c.scene_id
WHERE  sn.is_ending = 'N'
GROUP  BY sn.scene_id, sn.scene_name
ORDER  BY sn.scene_id;


-- ════════════════════════════════════════════════════════════════
--   SECTION C  :  GROUP BY + AGGREGATE QUERIES
--   (COUNT, AVG, MAX — useful for reports and analytics)
-- ════════════════════════════════════════════════════════════════

-- C1: How many scenes does each movie have?
SELECT m.title          AS movie_title,
       COUNT(sn.scene_id) AS total_scenes
FROM   Movies      m
JOIN   Story_Nodes sn  ON m.movie_id = sn.movie_id
GROUP  BY m.title;


-- C2: How many users completed each movie?
SELECT m.title          AS movie_title,
       COUNT(up.progress_id) AS players_who_finished
FROM   Movies        m
JOIN   User_Progress up ON m.movie_id = up.movie_id
WHERE  up.is_completed = 'Y'
GROUP  BY m.title;


-- C3: Which ending was reached the most?
SELECT sn.scene_name     AS ending_name,
       e.ending_type,
       COUNT(up.progress_id) AS times_reached
FROM   Story_Nodes   sn
JOIN   Endings       e   ON sn.scene_id = e.scene_id
JOIN   User_Progress up  ON sn.scene_id = up.scene_id
WHERE  up.is_completed = 'Y'
GROUP  BY sn.scene_name, e.ending_type
ORDER  BY times_reached DESC;


-- C4: How many choices did each user make in total?
SELECT u.username,
       COUNT(up.choice_made) AS total_choices_made
FROM   Users         u
JOIN   User_Progress up  ON u.user_id = up.user_id
WHERE  up.choice_made IS NOT NULL
GROUP  BY u.username
ORDER  BY total_choices_made DESC;


-- C5: Count of good, bad, and neutral endings
SELECT ending_type,
       COUNT(*) AS number_of_endings
FROM   Endings
GROUP  BY ending_type;


-- ════════════════════════════════════════════════════════════════
--   SECTION D  :  WHERE + SUBQUERY QUERIES
-- ════════════════════════════════════════════════════════════════

-- D1: Find users who have NOT finished any movie yet
SELECT username, email, joined_date
FROM   Users
WHERE  user_id NOT IN (
    SELECT DISTINCT user_id
    FROM   User_Progress
    WHERE  is_completed = 'Y'
);


-- D2: Find the scene that was visited the most times
SELECT sn.scene_name,
       COUNT(up.progress_id) AS visit_count
FROM   Story_Nodes   sn
JOIN   User_Progress up  ON sn.scene_id = up.scene_id
GROUP  BY sn.scene_name
HAVING COUNT(up.progress_id) = (
    SELECT MAX(COUNT(progress_id))
    FROM   User_Progress
    GROUP  BY scene_id
);


-- D3: Get all scenes that lead to an ending (their next scene is 7, 8, or 9)
SELECT sn.scene_name    AS scene,
       c.choice_text    AS choice,
       sn2.scene_name   AS ending
FROM   Choices     c
JOIN   Story_Nodes sn   ON c.scene_id      = sn.scene_id
JOIN   Story_Nodes sn2  ON c.next_scene_id = sn2.scene_id
WHERE  sn2.is_ending = 'Y';


-- D4: Show active users only (is_active = Y)
SELECT user_id, username, email
FROM   Users
WHERE  is_active = 'Y'
ORDER  BY joined_date;


-- ════════════════════════════════════════════════════════════════
--   SECTION E  :  UPDATE and DELETE  (CRUD)
-- ════════════════════════════════════════════════════════════════

-- E1: Mark a user as inactive (soft delete — safer than DELETE)
UPDATE Users
SET    is_active = 'N'
WHERE  username  = 'guest_viewer';

-- E2: Mark a user's session as completed
UPDATE User_Progress
SET    is_completed = 'Y'
WHERE  user_id = 4
AND    movie_id = 1;

-- E3: Correct a scene name (if needed)
UPDATE Story_Nodes
SET    scene_name = 'Awakening'
WHERE  scene_id   = 1;

-- E4: Delete a user's progress record (hard delete)
DELETE FROM User_Progress
WHERE  progress_id = 10;

-- Save all changes
COMMIT;

PROMPT
PROMPT ================================================================
PROMPT  ALL QUERIES DONE !
PROMPT ================================================================
