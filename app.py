import streamlit as st
import psycopg2
import pandas as pd

st.set_page_config(page_title="Disaster Management System", layout="wide")


def get_connection():
    try:
        url = st.secrets["DATABASE_URL"]
    except Exception:
        with open(".env") as f:
            url = f.read().strip().replace("DATABASE_URL=", "")
    return psycopg2.connect(url)


def run_query(sql, params=None):
    conn = get_connection()
    try:
        return pd.read_sql(sql, conn, params=params)
    finally:
        conn.close()


def run_command(sql, params=None):
    # runs INSERT / UPDATE / DELETE, returns an error text or None
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        conn.commit()
        cur.close()
        return None
    except Exception as e:
        conn.rollback()
        return str(e)
    finally:
        conn.close()


def check_login(username, password):
    df = run_query(
        """SELECT u.user_id, u.username, u.full_name, r.role_name
           FROM users u JOIN roles r ON u.role_id = r.role_id
           WHERE u.username = %s AND u.password_hash = %s AND u.is_active = TRUE""",
        (username, password),
    )
    if len(df) == 1:
        return df.iloc[0].to_dict()
    return None


def disasters_page(can_edit):
    st.header("Disasters")

    df = run_query(
        """SELECT d.disaster_id, d.name, d.type, d.severity, d.start_date,
                  d.status, r.city, r.district
           FROM disasters d
           JOIN regions r ON d.region_id = r.region_id
           ORDER BY d.disaster_id"""
    )
    st.dataframe(df)

    if not can_edit:
        st.info("You have view-only access on this page.")
        return

    regions = run_query("SELECT region_id, city, district FROM regions ORDER BY city, district")
    region_names = {}
    for row in regions.itertuples():
        region_names[int(row.region_id)] = row.city + " - " + row.district

    types = ["Earthquake", "Flood", "Fire", "Landslide", "Storm"]
    statuses = ["Active", "Under Control", "Closed"]

    tab1, tab2, tab3 = st.tabs(["Add", "Update", "Delete"])

    with tab1:
        name = st.text_input("Disaster name", key="add_name")
        dtype = st.selectbox("Type", types, key="add_type")
        severity = st.slider("Severity (1-5)", 1, 5, 3, key="add_sev")
        start_date = st.date_input("Start date", key="add_date")
        status = st.selectbox("Status", statuses, key="add_status")
        region_id = st.selectbox("Region", list(region_names.keys()),
                                 format_func=lambda x: region_names[x], key="add_region")
        if st.button("Add disaster"):
            if name.strip() == "":
                st.error("Name cannot be empty")
            else:
                err = run_command(
                    """INSERT INTO disasters (name, type, severity, start_date, status, region_id)
                       VALUES (%s, %s, %s, %s, %s, %s)""",
                    (name, dtype, severity, start_date, status, region_id),
                )
                if err:
                    st.error(err)
                else:
                    st.success("Disaster added")
                    st.rerun()

    with tab2:
        ids = [int(i) for i in df["disaster_id"]]
        names = dict(zip(ids, df["name"]))
        sel = st.selectbox("Choose disaster", ids,
                           format_func=lambda x: str(x) + " - " + names[x], key="upd_id")
        new_sev = st.slider("New severity (1-5)", 1, 5, 3, key="upd_sev")
        new_status = st.selectbox("New status", statuses, key="upd_status")
        if st.button("Update disaster"):
            err = run_command(
                "UPDATE disasters SET severity = %s, status = %s WHERE disaster_id = %s",
                (new_sev, new_status, sel),
            )
            if err:
                st.error(err)
            else:
                st.success("Disaster updated")
                st.rerun()

    with tab3:
        sel_del = st.selectbox("Choose disaster to delete", ids,
                               format_func=lambda x: str(x) + " - " + names[x], key="del_id")
        if st.button("Delete disaster"):
            err = run_command("DELETE FROM disasters WHERE disaster_id = %s", (sel_del,))
            if err:
                st.error("Cannot delete: this disaster is used by other tables (victims, team assignments).")
            else:
                st.success("Disaster deleted")
                st.rerun()
def shelters_page(can_edit):
    st.header("Shelters")

    df = run_query(
        """SELECT s.shelter_id, s.name, s.capacity, s.current_occupancy,
                  shelter_occupancy_rate(s.shelter_id) AS occupancy_percent,
                  r.city, r.district
           FROM shelters s
           JOIN regions r ON s.region_id = r.region_id
           ORDER BY s.shelter_id"""
    )
    st.dataframe(df)

    if not can_edit:
        st.info("You have view-only access on this page.")
        return

    regions = run_query("SELECT region_id, city, district FROM regions ORDER BY city, district")
    region_names = {}
    for row in regions.itertuples():
        region_names[int(row.region_id)] = row.city + " - " + row.district

    tab1, tab2, tab3 = st.tabs(["Add", "Update", "Delete"])

    with tab1:
        name = st.text_input("Shelter name", key="sh_add_name")
        capacity = st.number_input("Capacity", min_value=1, value=100, key="sh_add_cap")
        region_id = st.selectbox("Region", list(region_names.keys()),
                                 format_func=lambda x: region_names[x], key="sh_add_region")
        if st.button("Add shelter"):
            if name.strip() == "":
                st.error("Name cannot be empty")
            else:
                err = run_command(
                    "INSERT INTO shelters (name, capacity, region_id) VALUES (%s, %s, %s)",
                    (name, capacity, region_id),
                )
                if err:
                    st.error(err)
                else:
                    st.success("Shelter added")
                    st.rerun()

    ids = [int(i) for i in df["shelter_id"]]
    names = dict(zip(ids, df["name"]))

    with tab2:
        sel = st.selectbox("Choose shelter", ids,
                           format_func=lambda x: str(x) + " - " + names[x], key="sh_upd_id")
        new_cap = st.number_input("New capacity", min_value=1, value=100, key="sh_upd_cap")
        if st.button("Update shelter"):
            err = run_command(
                "UPDATE shelters SET capacity = %s WHERE shelter_id = %s",
                (new_cap, sel),
            )
            if err:
                st.error("Cannot update: capacity cannot be lower than current occupancy.")
            else:
                st.success("Shelter updated")
                st.rerun()

    with tab3:
        sel_del = st.selectbox("Choose shelter to delete", ids,
                               format_func=lambda x: str(x) + " - " + names[x], key="sh_del_id")
        if st.button("Delete shelter"):
            err = run_command("DELETE FROM shelters WHERE shelter_id = %s", (sel_del,))
            if err:
                st.error("Cannot delete: this shelter is used by other tables (victims, distributions).")
            else:
                st.success("Shelter deleted")
                st.rerun()


def victims_page(can_edit):
    st.header("Victims")

    df = run_query(
        """SELECT v.victim_id, v.full_name, v.age, v.health_status,
                  s.name AS shelter, d.name AS disaster
           FROM victims v
           LEFT JOIN shelters s ON v.shelter_id = s.shelter_id
           JOIN disasters d ON v.disaster_id = d.disaster_id
           ORDER BY v.victim_id"""
    )
    st.dataframe(df)

    if not can_edit:
        st.info("You have view-only access on this page.")
        return

    shelters = run_query("SELECT shelter_id, name FROM shelters ORDER BY shelter_id")
    shelter_names = {0: "No shelter"}
    for row in shelters.itertuples():
        shelter_names[int(row.shelter_id)] = row.name

    disasters = run_query("SELECT disaster_id, name FROM disasters ORDER BY disaster_id")
    disaster_names = {}
    for row in disasters.itertuples():
        disaster_names[int(row.disaster_id)] = row.name

    health = ["Healthy", "Injured", "Seriously Injured", "Missing"]

    tab1, tab2, tab3 = st.tabs(["Add", "Update", "Delete"])

    with tab1:
        full_name = st.text_input("Full name", key="v_add_name")
        age = st.number_input("Age", min_value=0, max_value=120, value=30, key="v_add_age")
        status = st.selectbox("Health status", health, key="v_add_health")
        disaster_id = st.selectbox("Disaster", list(disaster_names.keys()),
                                   format_func=lambda x: disaster_names[x], key="v_add_dis")
        shelter_id = st.selectbox("Shelter", list(shelter_names.keys()),
                                  format_func=lambda x: shelter_names[x], key="v_add_sh")
        if st.button("Add victim"):
            if full_name.strip() == "":
                st.error("Name cannot be empty")
            else:
                sh = None if shelter_id == 0 else shelter_id
                err = run_command(
                    """INSERT INTO victims (full_name, age, health_status, shelter_id, disaster_id)
                       VALUES (%s, %s, %s, %s, %s)""",
                    (full_name, age, status, sh, disaster_id),
                )
                if err:
                    st.error("Cannot add: the shelter may be full.")
                else:
                    st.success("Victim added")
                    st.rerun()

    ids = [int(i) for i in df["victim_id"]]
    names = dict(zip(ids, df["full_name"]))

    with tab2:
        sel = st.selectbox("Choose victim", ids,
                           format_func=lambda x: str(x) + " - " + names[x], key="v_upd_id")
        new_health = st.selectbox("New health status", health, key="v_upd_health")
        new_shelter = st.selectbox("New shelter", list(shelter_names.keys()),
                                   format_func=lambda x: shelter_names[x], key="v_upd_sh")
        if st.button("Update victim"):
            sh = None if new_shelter == 0 else new_shelter
            err = run_command(
                "UPDATE victims SET health_status = %s, shelter_id = %s WHERE victim_id = %s",
                (new_health, sh, sel),
            )
            if err:
                st.error("Cannot update: the shelter may be full.")
            else:
                st.success("Victim updated")
                st.rerun()

    with tab3:
        sel_del = st.selectbox("Choose victim to delete", ids,
                               format_func=lambda x: str(x) + " - " + names[x], key="v_del_id")
        if st.button("Delete victim"):
            err = run_command("DELETE FROM victims WHERE victim_id = %s", (sel_del,))
            if err:
                st.error(err)
            else:
                st.success("Victim deleted")
                st.rerun()


def teams_page(can_edit):
    st.header("Rescue Teams")

    df = run_query(
        """SELECT t.team_id, t.team_name, t.team_type, t.status, u.full_name AS leader
           FROM rescue_teams t
           LEFT JOIN users u ON t.leader_user_id = u.user_id
           ORDER BY t.team_id"""
    )
    st.dataframe(df)

    st.subheader("Assignments")
    adf = run_query(
        """SELECT a.assignment_id, t.team_name, d.name AS disaster, a.start_time, a.end_time
           FROM team_assignments a
           JOIN rescue_teams t ON a.team_id = t.team_id
           JOIN disasters d ON a.disaster_id = d.disaster_id
           ORDER BY a.assignment_id"""
    )
    st.dataframe(adf)

    if not can_edit:
        st.info("You have view-only access on this page.")
        return

    team_ids = [int(i) for i in df["team_id"]]
    team_names = dict(zip(team_ids, df["team_name"]))
    disasters = run_query("SELECT disaster_id, name FROM disasters ORDER BY disaster_id")
    disaster_names = {}
    for row in disasters.itertuples():
        disaster_names[int(row.disaster_id)] = row.name

    tab1, tab2, tab3 = st.tabs(["Assign team", "Close disaster", "Add / Delete team"])

    with tab1:
        team = st.selectbox("Team", team_ids, format_func=lambda x: team_names[x], key="t_as_team")
        dis = st.selectbox("Disaster", list(disaster_names.keys()),
                           format_func=lambda x: disaster_names[x], key="t_as_dis")
        if st.button("Assign team"):
            err = run_command("CALL assign_team(%s, %s)", (team, dis))
            if err:
                st.error("Cannot assign: the team may already be on duty.")
            else:
                st.success("Team assigned")
                st.rerun()

    with tab2:
        dis2 = st.selectbox("Disaster to close", list(disaster_names.keys()),
                            format_func=lambda x: disaster_names[x], key="t_cl_dis")
        if st.button("Close disaster"):
            err = run_command("CALL close_disaster(%s)", (dis2,))
            if err:
                st.error(err)
            else:
                st.success("Disaster closed, teams released")
                st.rerun()

    with tab3:
        new_name = st.text_input("New team name", key="t_add_name")
        new_type = st.selectbox("Team type", ["Search and Rescue", "Medical", "Logistics", "Fire Brigade"],
                                key="t_add_type")
        if st.button("Add team"):
            if new_name.strip() == "":
                st.error("Name cannot be empty")
            else:
                err = run_command(
                    "INSERT INTO rescue_teams (team_name, team_type) VALUES (%s, %s)",
                    (new_name, new_type),
                )
                if err:
                    st.error(err)
                else:
                    st.success("Team added")
                    st.rerun()
        del_team = st.selectbox("Team to delete", team_ids, format_func=lambda x: team_names[x], key="t_del")
        if st.button("Delete team"):
            err = run_command("DELETE FROM rescue_teams WHERE team_id = %s", (del_team,))
            if err:
                st.error("Cannot delete: this team has assignments.")
            else:
                st.success("Team deleted")
                st.rerun()


def resources_page(can_edit, user_id):
    st.header("Resources & Distributions")

    df = run_query(
        "SELECT resource_id, name, category, stock_quantity, critical_level FROM resources ORDER BY resource_id"
    )
    st.dataframe(df)

    st.subheader("Distributions")
    ddf = run_query(
        """SELECT d.dist_id, r.name AS resource, s.name AS shelter, u.full_name AS given_by,
                  d.quantity, d.dist_date
           FROM distributions d
           JOIN resources r ON d.resource_id = r.resource_id
           JOIN shelters s ON d.shelter_id = s.shelter_id
           JOIN users u ON d.user_id = u.user_id
           ORDER BY d.dist_id"""
    )
    st.dataframe(ddf)

    if not can_edit:
        st.info("You have view-only access on this page.")
        return

    res_ids = [int(i) for i in df["resource_id"]]
    res_names = dict(zip(res_ids, df["name"]))
    shelters = run_query("SELECT shelter_id, name FROM shelters ORDER BY shelter_id")
    shelter_names = {}
    for row in shelters.itertuples():
        shelter_names[int(row.shelter_id)] = row.name

    tab1, tab2, tab3 = st.tabs(["Distribute", "Add / Update resource", "Delete resource"])

    with tab1:
        res = st.selectbox("Resource", res_ids, format_func=lambda x: res_names[x], key="r_d_res")
        sh = st.selectbox("Shelter", list(shelter_names.keys()),
                          format_func=lambda x: shelter_names[x], key="r_d_sh")
        qty = st.number_input("Quantity", min_value=1, value=10, key="r_d_qty")
        if st.button("Distribute"):
            err = run_command(
                "INSERT INTO distributions (resource_id, shelter_id, user_id, quantity) VALUES (%s, %s, %s, %s)",
                (res, sh, user_id, qty),
            )
            if err:
                st.error("Cannot distribute: not enough stock.")
            else:
                st.success("Distribution saved, stock updated")
                st.rerun()

    with tab2:
        st.write("Add a new resource")
        n_name = st.text_input("Resource name", key="r_a_name")
        n_cat = st.selectbox("Category", ["Food", "Water", "Shelter", "Medicine", "Clothing"], key="r_a_cat")
        n_stock = st.number_input("Stock", min_value=0, value=100, key="r_a_stock")
        n_crit = st.number_input("Critical level", min_value=0, value=10, key="r_a_crit")
        if st.button("Add resource"):
            if n_name.strip() == "":
                st.error("Name cannot be empty")
            else:
                err = run_command(
                    "INSERT INTO resources (name, category, stock_quantity, critical_level) VALUES (%s, %s, %s, %s)",
                    (n_name, n_cat, n_stock, n_crit),
                )
                if err:
                    st.error(err)
                else:
                    st.success("Resource added")
                    st.rerun()
        st.write("Update stock of an existing resource")
        u_res = st.selectbox("Resource to update", res_ids, format_func=lambda x: res_names[x], key="r_u_res")
        u_stock = st.number_input("New stock quantity", min_value=0, value=100, key="r_u_stock")
        if st.button("Update stock"):
            err = run_command("UPDATE resources SET stock_quantity = %s WHERE resource_id = %s", (u_stock, u_res))
            if err:
                st.error(err)
            else:
                st.success("Stock updated")
                st.rerun()

    with tab3:
        d_res = st.selectbox("Resource to delete", res_ids, format_func=lambda x: res_names[x], key="r_del")
        if st.button("Delete resource"):
            err = run_command("DELETE FROM resources WHERE resource_id = %s", (d_res,))
            if err:
                st.error("Cannot delete: this resource has distributions.")
            else:
                st.success("Resource deleted")
                st.rerun()

def users_page():
    st.header("User Management")

    df = run_query(
        """SELECT u.user_id, u.username, u.full_name, u.email, r.role_name, u.is_active
           FROM users u
           JOIN roles r ON u.role_id = r.role_id
           ORDER BY u.user_id"""
    )
    st.dataframe(df)

    roles = run_query("SELECT role_id, role_name FROM roles ORDER BY role_id")
    role_names = {}
    for row in roles.itertuples():
        role_names[int(row.role_id)] = row.role_name

    ids = [int(i) for i in df["user_id"]]
    names = dict(zip(ids, df["username"]))

    tab1, tab2, tab3, tab4 = st.tabs(["Add", "Change role", "Activate / Deactivate", "Audit log"])

    with tab1:
        n_user = st.text_input("Username", key="u_add_user")
        n_pass = st.text_input("Password", key="u_add_pass")
        n_full = st.text_input("Full name", key="u_add_full")
        n_mail = st.text_input("Email", key="u_add_mail")
        n_role = st.selectbox("Role", list(role_names.keys()),
                              format_func=lambda x: role_names[x], key="u_add_role")
        if st.button("Add user"):
            if n_user.strip() == "" or n_pass.strip() == "" or n_full.strip() == "":
                st.error("Username, password and full name are required")
            else:
                err = run_command(
                    """INSERT INTO users (username, password_hash, full_name, email, role_id)
                       VALUES (%s, %s, %s, %s, %s)""",
                    (n_user, n_pass, n_full, n_mail if n_mail.strip() != "" else None, n_role),
                )
                if err:
                    st.error("Cannot add: username or email may already exist.")
                else:
                    st.success("User added")
                    st.rerun()

    with tab2:
        sel = st.selectbox("Choose user", ids,
                           format_func=lambda x: str(x) + " - " + names[x], key="u_role_id")
        new_role = st.selectbox("New role", list(role_names.keys()),
                                format_func=lambda x: role_names[x], key="u_role_new")
        if st.button("Change role"):
            err = run_command("UPDATE users SET role_id = %s WHERE user_id = %s", (new_role, sel))
            if err:
                st.error(err)
            else:
                st.success("Role changed (see the Audit log tab)")
                st.rerun()

    with tab3:
        sel2 = st.selectbox("Choose user", ids,
                            format_func=lambda x: str(x) + " - " + names[x], key="u_act_id")
        if st.button("Activate"):
            err = run_command("UPDATE users SET is_active = TRUE WHERE user_id = %s", (sel2,))
            if err:
                st.error(err)
            else:
                st.success("User activated")
                st.rerun()
        if st.button("Deactivate"):
            err = run_command("UPDATE users SET is_active = FALSE WHERE user_id = %s", (sel2,))
            if err:
                st.error(err)
            else:
                st.success("User deactivated")
                st.rerun()

    with tab4:
        st.write("Role changes are written here by a trigger.")
        logs = run_query(
            "SELECT log_id, table_name, action, record_id, details, changed_at FROM audit_log ORDER BY log_id DESC"
        )
        st.dataframe(logs)


def dashboard_page():
    st.header("Dashboard")

    st.subheader("1. Victims per disaster")
    st.dataframe(run_query(
        """SELECT d.name AS disaster, r.city, r.district, COUNT(v.victim_id) AS victim_count
           FROM disasters d
           JOIN regions r ON d.region_id = r.region_id
           LEFT JOIN victims v ON v.disaster_id = d.disaster_id
           GROUP BY d.name, r.city, r.district
           ORDER BY victim_count DESC"""
    ))

    st.subheader("2. Shelters with occupancy above 0")
    st.dataframe(run_query(
        """SELECT s.name, s.capacity, s.current_occupancy,
                  shelter_occupancy_rate(s.shelter_id) AS occupancy_percent
           FROM shelters s
           GROUP BY s.shelter_id, s.name, s.capacity, s.current_occupancy
           HAVING s.current_occupancy > 0"""
    ))

    st.subheader("3. Total distributed per category")
    df3 = run_query(
        """SELECT r.category, SUM(d.quantity) AS total_distributed
           FROM distributions d
           JOIN resources r ON d.resource_id = r.resource_id
           GROUP BY r.category
           ORDER BY total_distributed DESC"""
    )
    st.dataframe(df3)
    if len(df3) > 0:
        st.bar_chart(df3.set_index("category"))

    st.subheader("4. Average assignment duration per team (hours)")
    st.dataframe(run_query(
        """SELECT t.team_name,
                  ROUND(AVG(EXTRACT(EPOCH FROM (a.end_time - a.start_time)) / 3600), 1) AS avg_hours
           FROM team_assignments a
           JOIN rescue_teams t ON a.team_id = t.team_id
           WHERE a.end_time IS NOT NULL
           GROUP BY t.team_name
           ORDER BY avg_hours DESC"""
    ))

    st.subheader("5. Top 3 regions by number of victims")
    st.dataframe(run_query(
        """SELECT r.city, r.district, COUNT(v.victim_id) AS victim_count
           FROM victims v
           JOIN disasters d ON v.disaster_id = d.disaster_id
           JOIN regions r ON d.region_id = r.region_id
           GROUP BY r.city, r.district
           ORDER BY victim_count DESC
           LIMIT 3"""
    ))

    st.subheader("6. Resources below critical level")
    st.dataframe(run_query(
        """SELECT name, category, stock_quantity, critical_level
           FROM resources
           WHERE resource_id IN (SELECT resource_id FROM resources
                                 WHERE stock_quantity < critical_level)"""
    ))

    st.subheader("7. Teams with no active assignment")
    st.dataframe(run_query(
        """SELECT team_id, team_name, team_type
           FROM rescue_teams t
           WHERE NOT EXISTS (SELECT 1 FROM team_assignments a
                             WHERE a.team_id = t.team_id AND a.end_time IS NULL)"""
    ))


if "user" not in st.session_state:
    st.session_state.user = None

if st.session_state.user is None:
    st.title("Disaster Management System")
    st.subheader("Login")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        user = check_login(username, password)
        if user:
            st.session_state.user = user
            st.rerun()
        else:
            st.error("Wrong username or password")
else:
    user = st.session_state.user
    role = user["role_name"]

    st.sidebar.write("Logged in as: " + user["full_name"])
    st.sidebar.write("Role: " + role)
    if st.sidebar.button("Logout"):
        st.session_state.user = None
        st.rerun()

    menu = ["Home", "Disasters", "Shelters", "Victims", "Teams", "Resources", "Dashboard"]
    if role == "admin":
        menu.append("Users")
    page = st.sidebar.radio("Menu", menu)

    can_edit = role in ["admin", "coordinator"]

    if page == "Home":
        st.title("Welcome, " + user["full_name"])
        st.write("Your role: " + role)
    elif page == "Disasters":
        disasters_page(can_edit)
    elif page == "Shelters":
        shelters_page(can_edit)
    elif page == "Victims":
        victims_page(can_edit)
    elif page == "Teams":
        teams_page(can_edit)
    elif page == "Resources":
        resources_page(can_edit, int(user["user_id"]))
    elif page == "Dashboard":
        dashboard_page()
    elif page == "Users":
        users_page()