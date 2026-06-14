
-- ----------------------------------------------------------------
-- INSERT USERS  (5 sample users)
-- ----------------------------------------------------------------
INSERT INTO Users (user_id, username, email, password_hash)
VALUES (1, 'isha_cheema',  'isha@comsats.edu.pk',   'hash_isha_001');

INSERT INTO Users (user_id, username, email, password_hash)
VALUES (2, 'amna_rauf',    'amna@comsats.edu.pk',   'hash_amna_002');

INSERT INTO Users (user_id, username, email, password_hash)
VALUES (3, 'liba_fawad',   'liba@comsats.edu.pk',   'hash_liba_003');

INSERT INTO Users (user_id, username, email, password_hash)
VALUES (4, 'demo_user',    'demo@holoweave.pk',     'hash_demo_004');

INSERT INTO Users (user_id, username, email, password_hash)
VALUES (5, 'guest_viewer', 'guest@holoweave.pk',    'hash_guest_005');

PROMPT Users inserted: 5 rows.


-- ----------------------------------------------------------------
-- INSERT MOVIES  (exactly 2 movies from blueprint)
-- ----------------------------------------------------------------
INSERT INTO Movies (movie_id, title, genre, description, total_scenes)
VALUES (
    1,
    'Neon Escape',
    'Sci-Fi Thriller',
    'A desperate escape from a high-security AI research facility. Every choice you make changes your fate.',
    9
);

INSERT INTO Movies (movie_id, title, genre, description, total_scenes)
VALUES (
    2,
    'Shadow Protocol',
    'Mystery / Crime',
    'A detective unravels a dangerous conspiracy hidden inside the city''s most powerful corporation.',
    9
);

PROMPT Movies inserted: 2 rows.


-- ----------------------------------------------------------------
-- INSERT STORY_NODES
-- Scene IDs 1–6  =  normal scenes  (from blueprint table)
-- Scene IDs 7, 8, 9  =  endings
-- ----------------------------------------------------------------

-- Scene 1
INSERT INTO Story_Nodes (scene_id, movie_id, scene_name, scene_text, is_ending)
VALUES (
    1, 1,
    'Awakening',
    'Your eyes snap open. Bright fluorescent lights sting your vision. '
    || 'You are lying on a cold metal floor inside what looks like a research facility. '
    || 'A reinforced door stands to your left. A red warning light pulses above it. '
    || 'Somewhere down the corridor — metal footsteps approach.',
    'N'
);

-- Scene 2
INSERT INTO Story_Nodes (scene_id, movie_id, scene_name, scene_text, is_ending)
VALUES (
    2, 1,
    'Hallway',
    'You step into a long corridor bathed in cold blue light. '
    || 'A security robot rolls toward you, its optical sensor sweeping left and right. '
    || 'A magnetic access card lies on the floor nearby — someone must have dropped it. '
    || 'Your heart hammers. You have only seconds.',
    'N'
);

-- Scene 3
INSERT INTO Story_Nodes (scene_id, movie_id, scene_name, scene_text, is_ending)
VALUES (
    3, 1,
    'Ventilation Tunnel',
    'You squeeze into a narrow ventilation shaft. '
    || 'Cold metal walls press against your shoulders. '
    || 'The robot passes directly below you, oblivious. '
    || 'Ahead, a faint green glow suggests another room. '
    || 'Behind you: the corridor you came from.',
    'N'
);

-- Scene 4
INSERT INTO Story_Nodes (scene_id, movie_id, scene_name, scene_text, is_ending)
VALUES (
    4, 1,
    'Robot Battle',
    'You charge at the robot. It is heavier than you expected. '
    || 'Sparks fly as you wrestle with its chassis — '
    || 'and a magnetic access card falls loose from its chest panel. '
    || 'The robot recovers and its eye glows bright red. '
    || 'You have one second to decide.',
    'N'
);

-- Scene 5
INSERT INTO Story_Nodes (scene_id, movie_id, scene_name, scene_text, is_ending)
VALUES (
    5, 1,
    'Escape Route',
    'A green fire-exit sign glows at the end of the corridor. '
    || 'Through a cracked window you can see the city skyline — '
    || 'neon lights, rain, and freedom. '
    || 'But the laboratory behind you hums with secrets. '
    || 'Classified files sit unsecured on glowing terminals.',
    'N'
);

-- Scene 6
INSERT INTO Story_Nodes (scene_id, movie_id, scene_name, scene_text, is_ending)
VALUES (
    6, 1,
    'Secret Lab',
    'The secret laboratory is a cathedral of screens. '
    || 'Thousands of human neural scan files blink before you. '
    || 'Each file is stamped in red: ERASED. '
    || 'You hold the evidence that could bring this facility down. '
    || 'A terminal blinks two options: UPLOAD TO PUBLIC or DELETE ALL.',
    'N'
);

-- Ending 7
INSERT INTO Story_Nodes (scene_id, movie_id, scene_name, scene_text, is_ending)
VALUES (
    7, 1,
    'The Fugitive',
    'You escape into the neon rain. '
    || 'The city swallows you whole. '
    || 'No one will ever know what happened inside that facility. '
    || 'You live — quietly, carefully — always looking over your shoulder. '
    || '*** YOU CHOSE SURVIVAL ***',
    'Y'
);

-- Ending 8
INSERT INTO Story_Nodes (scene_id, movie_id, scene_name, scene_text, is_ending)
VALUES (
    8, 1,
    'The Whistleblower',
    'The data uploads in 4.7 seconds. '
    || 'Every screen in the city flickers with the leaked files. '
    || 'News drones swarm the facility within minutes. '
    || 'The corporation collapses within 48 hours. '
    || 'Your name becomes legend. Your face — erased forever. '
    || '*** YOU CHOSE THE TRUTH ***',
    'Y'
);

-- Ending 9
INSERT INTO Story_Nodes (scene_id, movie_id, scene_name, scene_text, is_ending)
VALUES (
    9, 1,
    'The Ghost',
    'The servers melt. The evidence turns to ash. '
    || 'No one will ever know what happened here. '
    || 'Not even you — once they find you. '
    || 'Some secrets are better buried with their keepers. '
    || '*** YOU CHOSE SILENCE ***',
    'Y'
);

PROMPT Story_Nodes inserted: 9 rows.


-- ----------------------------------------------------------------
-- INSERT CHOICES
-- Exactly matches the blueprint table (scene IDs and next_scene_id)
-- ----------------------------------------------------------------

-- Scene 1 choices
INSERT INTO Choices (choice_id, scene_id, choice_text, next_scene_id)
VALUES (1,  1, 'Open the Door',     2);

INSERT INTO Choices (choice_id, scene_id, choice_text, next_scene_id)
VALUES (2,  1, 'Stay Hidden',       3);

-- Scene 2 choices
INSERT INTO Choices (choice_id, scene_id, choice_text, next_scene_id)
VALUES (3,  2, 'Fight the Robot',   4);

INSERT INTO Choices (choice_id, scene_id, choice_text, next_scene_id)
VALUES (4,  2, 'Sneak Away',        5);

-- Scene 3 choices
INSERT INTO Choices (choice_id, scene_id, choice_text, next_scene_id)
VALUES (5,  3, 'Continue Crawling', 5);

INSERT INTO Choices (choice_id, scene_id, choice_text, next_scene_id)
VALUES (6,  3, 'Go Back',           2);

-- Scene 4 choices
INSERT INTO Choices (choice_id, scene_id, choice_text, next_scene_id)
VALUES (7,  4, 'Use the Card',      6);

INSERT INTO Choices (choice_id, scene_id, choice_text, next_scene_id)
VALUES (8,  4, 'Ignore the Card',   5);

-- Scene 5 choices
INSERT INTO Choices (choice_id, scene_id, choice_text, next_scene_id)
VALUES (9,  5, 'Escape the Facility',  7);

INSERT INTO Choices (choice_id, scene_id, choice_text, next_scene_id)
VALUES (10, 5, 'Search the Lab Again', 6);

-- Scene 6 choices
INSERT INTO Choices (choice_id, scene_id, choice_text, next_scene_id)
VALUES (11, 6, 'Expose the Truth',     8);

INSERT INTO Choices (choice_id, scene_id, choice_text, next_scene_id)
VALUES (12, 6, 'Destroy the Evidence', 9);

PROMPT Choices inserted: 12 rows.


-- ----------------------------------------------------------------
-- INSERT ENDINGS  (scenes 7, 8, 9)
-- ----------------------------------------------------------------
INSERT INTO Endings (ending_id, scene_id, ending_title, ending_type, moral_lesson)
VALUES (
    1, 7,
    'The Fugitive',
    'NEUTRAL',
    'Sometimes staying alive means staying silent. Survival is its own kind of courage.'
);

INSERT INTO Endings (ending_id, scene_id, ending_title, ending_type, moral_lesson)
VALUES (
    2, 8,
    'The Whistleblower',
    'GOOD',
    'Truth has a cost — but so does silence. Choosing honesty can change the world.'
);

INSERT INTO Endings (ending_id, scene_id, ending_title, ending_type, moral_lesson)
VALUES (
    3, 9,
    'The Ghost',
    'BAD',
    'Burying the truth buries a piece of yourself. Some choices cannot be undone.'
);

PROMPT Endings inserted: 3 rows.


-- ----------------------------------------------------------------
-- INSERT USER_PROGRESS  (sample records showing users playing)
-- ----------------------------------------------------------------
INSERT INTO User_Progress (progress_id, user_id, movie_id, scene_id, choice_made, is_completed)
VALUES (1, 1, 1, 1, NULL, 'N');

INSERT INTO User_Progress (progress_id, user_id, movie_id, scene_id, choice_made, is_completed)
VALUES (2, 1, 1, 2, 'Open the Door', 'N');

INSERT INTO User_Progress (progress_id, user_id, movie_id, scene_id, choice_made, is_completed)
VALUES (3, 1, 1, 4, 'Fight the Robot', 'N');

INSERT INTO User_Progress (progress_id, user_id, movie_id, scene_id, choice_made, is_completed)
VALUES (4, 1, 1, 6, 'Use the Card', 'N');

INSERT INTO User_Progress (progress_id, user_id, movie_id, scene_id, choice_made, is_completed)
VALUES (5, 1, 1, 8, 'Expose the Truth', 'Y');

INSERT INTO User_Progress (progress_id, user_id, movie_id, scene_id, choice_made, is_completed)
VALUES (6, 2, 1, 1, NULL, 'N');

INSERT INTO User_Progress (progress_id, user_id, movie_id, scene_id, choice_made, is_completed)
VALUES (7, 2, 1, 3, 'Stay Hidden', 'N');

INSERT INTO User_Progress (progress_id, user_id, movie_id, scene_id, choice_made, is_completed)
VALUES (8, 2, 1, 5, 'Continue Crawling', 'N');

INSERT INTO User_Progress (progress_id, user_id, movie_id, scene_id, choice_made, is_completed)
VALUES (9, 2, 1, 7, 'Escape the Facility', 'Y');

INSERT INTO User_Progress (progress_id, user_id, movie_id, scene_id, choice_made, is_completed)
VALUES (10, 3, 1, 1, NULL, 'N');

INSERT INTO User_Progress (progress_id, user_id, movie_id, scene_id, choice_made, is_completed)
VALUES (11, 3, 1, 9, 'Destroy the Evidence', 'Y');

PROMPT User_Progress inserted: 11 rows.

COMMIT;

PROMPT
PROMPT ================================================================
PROMPT  ALL DATA INSERTED AND COMMITTED SUCCESSFULLY !
PROMPT ================================================================
