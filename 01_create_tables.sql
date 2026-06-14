BEGIN EXECUTE IMMEDIATE 'DROP TABLE User_Progress  CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE Choices        CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE Endings        CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE Story_Nodes    CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE Movies         CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
BEGIN EXECUTE IMMEDIATE 'DROP TABLE Users          CASCADE CONSTRAINTS'; EXCEPTION WHEN OTHERS THEN NULL; END;
/
PROMPT Old tables removed. Creating fresh tables now...

-- ================================================================
--   TABLE 1 : Users
--   Stores everyone who uses the Holo-Weave platform
-- ================================================================
CREATE TABLE Users (
    user_id       NUMBER         PRIMARY KEY,
    username      VARCHAR2(50)   NOT NULL UNIQUE,
    email         VARCHAR2(100)  NOT NULL UNIQUE,
    password_hash VARCHAR2(200)  NOT NULL,
    joined_date   DATE           DEFAULT SYSDATE,
    is_active     CHAR(1)        DEFAULT 'Y'
                                 CHECK (is_active IN ('Y', 'N'))
);

COMMENT ON TABLE  Users              IS 'All registered users of the Holo-Weave platform';
COMMENT ON COLUMN Users.user_id      IS 'Unique number for each user';
COMMENT ON COLUMN Users.username     IS 'Login name chosen by the user';
COMMENT ON COLUMN Users.password_hash IS 'Encrypted password — never store plain text';

PROMPT Table USERS created.


-- ================================================================
--   TABLE 2 : Movies
--   The two interactive films in the project
-- ================================================================
CREATE TABLE Movies (
    movie_id     NUMBER         PRIMARY KEY,
    title        VARCHAR2(100)  NOT NULL UNIQUE,
    genre        VARCHAR2(60)   NOT NULL,
    description  VARCHAR2(500),
    total_scenes NUMBER         DEFAULT 0,
    is_published CHAR(1)        DEFAULT 'Y'
                                CHECK (is_published IN ('Y', 'N'))
);

COMMENT ON TABLE  Movies            IS 'Interactive movies available on the platform';
COMMENT ON COLUMN Movies.movie_id   IS 'Unique number for each movie';
COMMENT ON COLUMN Movies.title      IS 'Name of the movie';

PROMPT Table MOVIES created.


-- ================================================================
--   TABLE 3 : Story_Nodes
--   Every single scene in every movie
--   scene_id matches the blueprint table exactly (1 to 9)
-- ================================================================
CREATE TABLE Story_Nodes (
    scene_id     NUMBER         PRIMARY KEY,
    movie_id     NUMBER         NOT NULL,
    scene_name   VARCHAR2(100)  NOT NULL,
    scene_text   VARCHAR2(2000) NOT NULL,
    is_ending    CHAR(1)        DEFAULT 'N'
                                CHECK (is_ending IN ('Y', 'N')),

    -- Foreign Key: each scene belongs to one movie
    CONSTRAINT fk_scene_movie
        FOREIGN KEY (movie_id)
        REFERENCES Movies(movie_id)
        ON DELETE CASCADE
);

COMMENT ON TABLE  Story_Nodes           IS 'All scenes / story nodes for every movie';
COMMENT ON COLUMN Story_Nodes.scene_id  IS 'Scene number (1–9 as per blueprint)';
COMMENT ON COLUMN Story_Nodes.movie_id  IS 'Which movie this scene belongs to';
COMMENT ON COLUMN Story_Nodes.is_ending IS 'Y = this scene is a story ending, N = normal scene';

PROMPT Table STORY_NODES created.


-- ================================================================
--   TABLE 4 : Choices
--   The two choices available at each non-ending scene
--   next_scene_id links to the next Story_Node
-- ================================================================
CREATE TABLE Choices (
    choice_id     NUMBER         PRIMARY KEY,
    scene_id      NUMBER         NOT NULL,
    choice_text   VARCHAR2(200)  NOT NULL,
    next_scene_id NUMBER         NOT NULL,

    -- Foreign Key: choice belongs to a scene
    CONSTRAINT fk_choice_scene
        FOREIGN KEY (scene_id)
        REFERENCES Story_Nodes(scene_id)
        ON DELETE CASCADE,

    -- Foreign Key: next scene must also exist
    CONSTRAINT fk_choice_next
        FOREIGN KEY (next_scene_id)
        REFERENCES Story_Nodes(scene_id)
);

COMMENT ON TABLE  Choices               IS 'The two choices a user sees at each scene';
COMMENT ON COLUMN Choices.scene_id      IS 'The scene where this choice appears';
COMMENT ON COLUMN Choices.next_scene_id IS 'Which scene opens after picking this choice';

PROMPT Table CHOICES created.


-- ================================================================
--   TABLE 5 : Endings
--   The three possible endings (scenes 7, 8, 9)
-- ================================================================
CREATE TABLE Endings (
    ending_id    NUMBER         PRIMARY KEY,
    scene_id     NUMBER         NOT NULL UNIQUE,
    ending_title VARCHAR2(100)  NOT NULL,
    ending_type  VARCHAR2(50)   DEFAULT 'NEUTRAL'
                                CHECK (ending_type IN ('GOOD', 'BAD', 'NEUTRAL')),
    moral_lesson VARCHAR2(300),

    -- Foreign Key: ending is linked to a Story_Node
    CONSTRAINT fk_ending_scene
        FOREIGN KEY (scene_id)
        REFERENCES Story_Nodes(scene_id)
);

COMMENT ON TABLE  Endings              IS 'Describes the three story endings in detail';
COMMENT ON COLUMN Endings.ending_type  IS 'Whether this ending is GOOD, BAD, or NEUTRAL';
COMMENT ON COLUMN Endings.moral_lesson IS 'Short moral / theme of this ending';

PROMPT Table ENDINGS created.


-- ================================================================
--   TABLE 6 : User_Progress
--   Tracks which scene each user is currently on
-- ================================================================
CREATE TABLE User_Progress (
    progress_id   NUMBER       PRIMARY KEY,
    user_id       NUMBER       NOT NULL,
    movie_id      NUMBER       NOT NULL,
    scene_id      NUMBER       NOT NULL,
    choice_made   VARCHAR2(200),
    visited_at    DATE         DEFAULT SYSDATE,
    is_completed  CHAR(1)      DEFAULT 'N'
                               CHECK (is_completed IN ('Y', 'N')),

    -- Foreign Keys
    CONSTRAINT fk_prog_user
        FOREIGN KEY (user_id)
        REFERENCES Users(user_id),

    CONSTRAINT fk_prog_movie
        FOREIGN KEY (movie_id)
        REFERENCES Movies(movie_id),

    CONSTRAINT fk_prog_scene
        FOREIGN KEY (scene_id)
        REFERENCES Story_Nodes(scene_id)
);

COMMENT ON TABLE  User_Progress             IS 'Records every scene each user visits';
COMMENT ON COLUMN User_Progress.choice_made IS 'The exact button the user clicked';
COMMENT ON COLUMN User_Progress.is_completed IS 'Y = user reached an ending';

PROMPT Table USER_PROGRESS created.
PROMPT
PROMPT ================================================================
PROMPT  ALL 6 TABLES CREATED SUCCESSFULLY !
PROMPT ================================================================
