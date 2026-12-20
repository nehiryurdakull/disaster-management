-- 4.1 Function: shelter_occupancy_rate
CREATE OR REPLACE FUNCTION shelter_occupancy_rate(p_shelter_id INT)
RETURNS NUMERIC AS $$
DECLARE
    rate NUMERIC;
BEGIN
    SELECT ROUND(current_occupancy * 100.0 / capacity, 1) INTO rate
    FROM shelters
    WHERE shelter_id = p_shelter_id;
    RETURN rate;
END;
$$ LANGUAGE plpgsql;
 
-- test
SELECT shelter_id, name, capacity, current_occupancy,
       shelter_occupancy_rate(shelter_id) AS occupancy_percent
FROM shelters ORDER BY shelter_id;

-- 4.2 Triggers on victims
CREATE OR REPLACE FUNCTION victim_insert_fn()
RETURNS TRIGGER AS $$
DECLARE
    cap INT;
    occ INT;
BEGIN
    IF NEW.shelter_id IS NOT NULL THEN
        SELECT capacity, current_occupancy INTO cap, occ
        FROM shelters WHERE shelter_id = NEW.shelter_id;
 
        IF occ >= cap THEN
            RAISE EXCEPTION 'Shelter is full';
        END IF;
 
        UPDATE shelters SET current_occupancy = current_occupancy + 1
        WHERE shelter_id = NEW.shelter_id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
 
CREATE TRIGGER victim_insert_trg
AFTER INSERT ON victims
FOR EACH ROW EXECUTE FUNCTION victim_insert_fn();
 
CREATE OR REPLACE FUNCTION victim_update_fn()
RETURNS TRIGGER AS $$
DECLARE
    cap INT;
    occ INT;
BEGIN
    IF NEW.shelter_id IS DISTINCT FROM OLD.shelter_id THEN
        IF OLD.shelter_id IS NOT NULL THEN
            UPDATE shelters SET current_occupancy = current_occupancy - 1
            WHERE shelter_id = OLD.shelter_id;
        END IF;
 
        IF NEW.shelter_id IS NOT NULL THEN
            SELECT capacity, current_occupancy INTO cap, occ
            FROM shelters WHERE shelter_id = NEW.shelter_id;
 
            IF occ >= cap THEN
                RAISE EXCEPTION 'Shelter is full';
            END IF;
 
            UPDATE shelters SET current_occupancy = current_occupancy + 1
            WHERE shelter_id = NEW.shelter_id;
        END IF;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
 
CREATE TRIGGER victim_update_trg
AFTER UPDATE ON victims
FOR EACH ROW EXECUTE FUNCTION victim_update_fn();
 
CREATE OR REPLACE FUNCTION victim_delete_fn()
RETURNS TRIGGER AS $$
BEGIN
    IF OLD.shelter_id IS NOT NULL THEN
        UPDATE shelters SET current_occupancy = current_occupancy - 1
        WHERE shelter_id = OLD.shelter_id;
    END IF;
    RETURN OLD;
END;
$$ LANGUAGE plpgsql;
 
CREATE TRIGGER victim_delete_trg
AFTER DELETE ON victims
FOR EACH ROW EXECUTE FUNCTION victim_delete_fn();
 
-- test
UPDATE victims SET shelter_id = 1 WHERE victim_id IN (1, 2, 3);

-- 4.3 Trigger on distributions: distribution_stock_trg
CREATE OR REPLACE FUNCTION distribution_stock_fn()
RETURNS TRIGGER AS $$
DECLARE
    current_stock INT;
BEGIN
    SELECT stock_quantity INTO current_stock
    FROM resources WHERE resource_id = NEW.resource_id;
 
    IF current_stock < NEW.quantity THEN
        RAISE EXCEPTION 'Not enough stock';
    END IF;
 
    UPDATE resources SET stock_quantity = stock_quantity - NEW.quantity
    WHERE resource_id = NEW.resource_id;
 
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
 
CREATE TRIGGER distribution_stock_trg
BEFORE INSERT ON distributions
FOR EACH ROW EXECUTE FUNCTION distribution_stock_fn();
 
-- test
INSERT INTO distributions (resource_id, shelter_id, user_id, quantity) VALUES (1, 1, 2, 100);
INSERT INTO distributions (resource_id, shelter_id, user_id, quantity) VALUES (6, 1, 2, 500);

-- 4.4 Trigger on users: user_audit_trg
CREATE OR REPLACE FUNCTION user_audit_fn()
RETURNS TRIGGER AS $$
BEGIN
    IF OLD.role_id IS DISTINCT FROM NEW.role_id THEN
        INSERT INTO audit_log (table_name, action, record_id, details)
        VALUES ('users', 'UPDATE', NEW.user_id,
                'role changed from ' || OLD.role_id || ' to ' || NEW.role_id);
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
 
CREATE TRIGGER user_audit_trg
AFTER UPDATE ON users
FOR EACH ROW EXECUTE FUNCTION user_audit_fn();

-- 4.5 Procedure: assign_team
CREATE OR REPLACE PROCEDURE assign_team(p_team_id INT, p_disaster_id INT)
LANGUAGE plpgsql AS $$
DECLARE
    team_status VARCHAR(20);
BEGIN
    SELECT status INTO team_status FROM rescue_teams WHERE team_id = p_team_id;
 
    IF team_status = 'On Duty' THEN
        RAISE EXCEPTION 'Team is already on duty';
    END IF;
 
    INSERT INTO team_assignments (team_id, disaster_id) VALUES (p_team_id, p_disaster_id);
    UPDATE rescue_teams SET status = 'On Duty' WHERE team_id = p_team_id;
END;
$$;
 
-- test
CALL assign_team(3, 4);
SELECT team_id, team_name, status FROM rescue_teams ORDER BY team_id;

-- 4.6 Procedure: close_disaster
CREATE OR REPLACE PROCEDURE close_disaster(p_disaster_id INT)
LANGUAGE plpgsql AS $$
BEGIN
    UPDATE rescue_teams SET status = 'Available'
    WHERE team_id IN (SELECT team_id FROM team_assignments
                      WHERE disaster_id = p_disaster_id AND end_time IS NULL);
 
    UPDATE team_assignments SET end_time = NOW()
    WHERE disaster_id = p_disaster_id AND end_time IS NULL;
 
    UPDATE disasters SET status = 'Closed' WHERE disaster_id = p_disaster_id;
END;
$$;
 
-- test
CALL close_disaster(4);
SELECT disaster_id, name, status FROM disasters ORDER BY disaster_id;
