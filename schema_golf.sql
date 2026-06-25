-- ============================
-- TABLE: course
-- ============================
CREATE TABLE course (
    id              VARCHAR(50) PRIMARY KEY,
    name            VARCHAR(255) NOT NULL,
    club_name       VARCHAR(255),
    rating          DECIMAL(4,1),
    slope           INT
);

-- ============================
-- TABLE: course_tee
-- ============================
CREATE TABLE course_tee (
    id              VARCHAR(50) PRIMARY KEY,
    course_id       VARCHAR(50) NOT NULL,
    name            VARCHAR(50),
    gender          VARCHAR(10),
    cr              DECIMAL(4,1),
    slope           INT,
    length_total    INT,
    FOREIGN KEY (course_id) REFERENCES course(id)
);

-- ============================
-- TABLE: course_hole
-- ============================
CREATE TABLE course_hole (
    id                  VARCHAR(50) PRIMARY KEY,
    course_id           VARCHAR(50) NOT NULL,
    course_tee_id       VARCHAR(50) NOT NULL,
    hole_number         INT NOT NULL,
    par                 INT NOT NULL,
    hcp                 INT,
    length              INT,
    tee_lat             DOUBLE,
    tee_lng             DOUBLE,
    green_lat           DOUBLE,
    green_lng           DOUBLE,
    FOREIGN KEY (course_id) REFERENCES course(id),
    FOREIGN KEY (course_tee_id) REFERENCES course_tee(id)
);

-- ============================
-- TABLE: round
-- ============================
CREATE TABLE round (
    id              VARCHAR(50) PRIMARY KEY,
    course_id       VARCHAR(50) NOT NULL,
    course_tee_id   VARCHAR(50) NOT NULL,
    date_played     DATETIME,
    start_hole      INT,
    holes_played    INT,
    total_score     INT,
    total_putts     INT,
    source          VARCHAR(50),
    FOREIGN KEY (course_id) REFERENCES course(id),
    FOREIGN KEY (course_tee_id) REFERENCES course_tee(id)
);

-- ============================
-- TABLE: club
-- ============================
CREATE TABLE club (
    id              VARCHAR(50) PRIMARY KEY,
    round_id        VARCHAR(50) NOT NULL,
    name            VARCHAR(255),
    brand           VARCHAR(255),
    type            VARCHAR(50),
    loft            DECIMAL(4,1),
    FOREIGN KEY (round_id) REFERENCES round(id)
);

-- ============================
-- TABLE: shot
-- ============================
CREATE TABLE shot (
    id              VARCHAR(50) PRIMARY KEY,
    round_id        VARCHAR(50) NOT NULL,
    course_hole_id  VARCHAR(50) NOT NULL,
    number          INT NOT NULL,
    club_id         VARCHAR(50),
    shot_type       VARCHAR(50),
    shot_from       VARCHAR(50),
    shot_to         VARCHAR(50),
    source          VARCHAR(50),
    verified        BOOLEAN,
    start_lat       DOUBLE,
    start_lng       DOUBLE,
    end_lat         DOUBLE,
    end_lng         DOUBLE,
    FOREIGN KEY (round_id) REFERENCES round(id),
    FOREIGN KEY (course_hole_id) REFERENCES course_hole(id),
    FOREIGN KEY (club_id) REFERENCES club(id)
);

-- ============================
-- TABLE: round_hole
-- ============================
CREATE TABLE round_hole (
    id                      INT AUTO_INCREMENT PRIMARY KEY,
    round_id                VARCHAR(50) NOT NULL,
    course_hole_id          VARCHAR(50) NOT NULL,
    hole_number             INT NOT NULL,
    score                   INT,
    putts                   INT,
    fir                     BOOLEAN,
    gir                     BOOLEAN,
    penalties               INT,
    approach_distance       DOUBLE,
    first_putt_distance     DOUBLE,
    up_and_down             BOOLEAN,
    sand_save               BOOLEAN,
    FOREIGN KEY (round_id) REFERENCES round(id),
    FOREIGN KEY (course_hole_id) REFERENCES course_hole(id)
);

-- ============================
-- OPTIONAL: Strokes Gained
-- ============================
ALTER TABLE round_hole
ADD COLUMN sg_off_tee      DOUBLE,
ADD COLUMN sg_approach     DOUBLE,
ADD COLUMN sg_short_game   DOUBLE,
ADD COLUMN sg_putting      DOUBLE;
