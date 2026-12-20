CREATE TABLE roles (
    role_id     SERIAL PRIMARY KEY,
    role_name   VARCHAR(30) NOT NULL UNIQUE,
    description VARCHAR(200)
);
 
CREATE TABLE users (
    user_id        SERIAL PRIMARY KEY,
    username       VARCHAR(50)  NOT NULL UNIQUE,
    password_hash  VARCHAR(255) NOT NULL,
    full_name      VARCHAR(100) NOT NULL,
    email          VARCHAR(100) UNIQUE,
    role_id        INT NOT NULL REFERENCES roles(role_id),
    is_active      BOOLEAN DEFAULT TRUE,
    created_at     TIMESTAMP DEFAULT NOW()
);
 
CREATE TABLE regions (
    region_id   SERIAL PRIMARY KEY,
    city        VARCHAR(50) NOT NULL,
    district    VARCHAR(50) NOT NULL,
    population  INT CHECK (population >= 0),
    UNIQUE (city, district)
);
 
CREATE TABLE disasters (
    disaster_id  SERIAL PRIMARY KEY,
    name         VARCHAR(100) NOT NULL,
    type         VARCHAR(30)  NOT NULL
                 CHECK (type IN ('Earthquake','Flood','Fire','Landslide','Storm')),
    severity     INT NOT NULL CHECK (severity BETWEEN 1 AND 5),
    start_date   DATE NOT NULL DEFAULT CURRENT_DATE,
    status       VARCHAR(20) NOT NULL DEFAULT 'Active'
                 CHECK (status IN ('Active','Under Control','Closed')),
    region_id    INT NOT NULL REFERENCES regions(region_id)
);
 
CREATE TABLE shelters (
    shelter_id         SERIAL PRIMARY KEY,
    name               VARCHAR(100) NOT NULL,
    capacity           INT NOT NULL CHECK (capacity > 0),
    current_occupancy  INT NOT NULL DEFAULT 0 CHECK (current_occupancy >= 0),
    region_id          INT NOT NULL REFERENCES regions(region_id),
    CHECK (current_occupancy <= capacity)
);
 
CREATE TABLE victims (
    victim_id      SERIAL PRIMARY KEY,
    full_name      VARCHAR(100) NOT NULL,
    age            INT CHECK (age BETWEEN 0 AND 120),
    health_status  VARCHAR(20) NOT NULL DEFAULT 'Healthy'
                   CHECK (health_status IN ('Healthy','Injured','Seriously Injured','Missing')),
    shelter_id     INT REFERENCES shelters(shelter_id),
    disaster_id    INT NOT NULL REFERENCES disasters(disaster_id)
);
 
CREATE TABLE rescue_teams (
    team_id         SERIAL PRIMARY KEY,
    team_name       VARCHAR(100) NOT NULL UNIQUE,
    team_type       VARCHAR(30) NOT NULL
                    CHECK (team_type IN ('Search and Rescue','Medical','Logistics','Fire Brigade')),
    status          VARCHAR(20) NOT NULL DEFAULT 'Available'
                    CHECK (status IN ('Available','On Duty')),
    leader_user_id  INT REFERENCES users(user_id)
);
 
CREATE TABLE team_assignments (
    assignment_id  SERIAL PRIMARY KEY,
    team_id        INT NOT NULL REFERENCES rescue_teams(team_id),
    disaster_id    INT NOT NULL REFERENCES disasters(disaster_id),
    start_time     TIMESTAMP NOT NULL DEFAULT NOW(),
    end_time       TIMESTAMP,
    CHECK (end_time IS NULL OR end_time >= start_time)
);
 
CREATE TABLE resources (
    resource_id     SERIAL PRIMARY KEY,
    name            VARCHAR(100) NOT NULL UNIQUE,
    category        VARCHAR(30) NOT NULL
                    CHECK (category IN ('Food','Water','Shelter','Medicine','Clothing')),
    stock_quantity  INT NOT NULL DEFAULT 0 CHECK (stock_quantity >= 0),
    critical_level  INT NOT NULL DEFAULT 10 CHECK (critical_level >= 0)
);
 
CREATE TABLE distributions (
    dist_id      SERIAL PRIMARY KEY,
    resource_id  INT NOT NULL REFERENCES resources(resource_id),
    shelter_id   INT NOT NULL REFERENCES shelters(shelter_id),
    user_id      INT NOT NULL REFERENCES users(user_id),
    quantity     INT NOT NULL CHECK (quantity > 0),
    dist_date    DATE NOT NULL DEFAULT CURRENT_DATE
);
 
CREATE TABLE audit_log (
    log_id      SERIAL PRIMARY KEY,
    table_name  VARCHAR(50) NOT NULL,
    action      VARCHAR(10) NOT NULL,
    record_id   INT,
    details     VARCHAR(300),
    changed_at  TIMESTAMP DEFAULT NOW()
);
