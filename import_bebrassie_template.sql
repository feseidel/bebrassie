-- ============================================
-- INSERT TEMPLATE FOR COURSE
-- ============================================
INSERT INTO course (id, name, club_name, rating, slope)
VALUES ('<course_id>', '<course_name>', '<club_name>', <rating>, <slope>);

-- ============================================
-- INSERT TEMPLATE FOR COURSE TEE
-- ============================================
INSERT INTO course_tee (id, course_id, name, gender, cr, slope, length_total)
VALUES ('<tee_id>', '<course_id>', '<tee_name>', '<gender>', <cr>, <slope>, <length_total>);

-- ============================================
-- INSERT TEMPLATE FOR COURSE HOLE
-- ============================================
INSERT INTO course_hole (
    id, course_id, course_tee_id, hole_number, par, hcp, length,
    tee_lat, tee_lng, green_lat, green_lng
)
VALUES (
    '<course_hole_id>', '<course_id>', '<tee_id>', <hole_number>, <par>, <hcp>, <length>,
    <tee_lat>, <tee_lng>, <green_lat>, <green_lng>
);

-- ============================================
-- INSERT TEMPLATE FOR ROUND
-- ============================================
INSERT INTO round (
    id, course_id, course_tee_id, date_played, start_hole,
    holes_played, total_score, total_putts, source
)
VALUES (
    '<round_id>', '<course_id>', '<tee_id>', '<date_played>', <start_hole>,
    <holes_played>, <total_score>, <total_putts>, '<source>'
);

-- ============================================
-- INSERT TEMPLATE FOR CLUB
-- ============================================
INSERT INTO club (id, round_id, name, brand, type, loft)
VALUES ('<club_id>', '<round_id>', '<name>', '<brand>', '<type>', <loft>);

-- ============================================
-- INSERT TEMPLATE FOR SHOT
-- ============================================
INSERT INTO shot (
    id, round_id, course_hole_id, number, club_id,
    shot_type, shot_from, shot_to, source, verified,
    start_lat, start_lng, end_lat, end_lng
)
VALUES (
    '<shot_id>', '<round_id>', '<course_hole_id>', <number>, '<club_id>',
    '<shot_type>', '<shot_from>', '<shot_to>', '<source>', <verified>,
    <start_lat>, <start_lng>, <end_lat>, <end_lng>
);

-- ============================================
-- INSERT TEMPLATE FOR ROUND_HOLE (calculated)
-- ============================================
INSERT INTO round_hole (
    round_id, course_hole_id, hole_number, score, putts, fir, gir,
    penalties, approach_distance, first_putt_distance,
    up_and_down, sand_save,
    sg_off_tee, sg_approach, sg_short_game, sg_putting
)
VALUES (
    '<round_id>', '<course_hole_id>', <hole_number>, <score>, <putts>, <fir>, <gir>,
    <penalties>, <approach_distance>, <first_putt_distance>,
    <up_and_down>, <sand_save>,
    <sg_off_tee>, <sg_approach>, <sg_short_game>, <sg_putting>
);
