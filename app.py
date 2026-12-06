import streamlit as st

from config import APP_NAME, IMAGE_DIR
from services.authentication import AuthenticationError, AuthenticationManager
from services.booking_manager import BookingManager
from services.calculator import CostCalculator
from services.service_catalog import ServiceCatalog
from services.translations import TRANSLATIONS
from storage.csv_storage import CSVStorage, StorageError


st.set_page_config(
    page_title="SAHULAT | Home services, made simple",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    :root { --blue:#2563EB; --navy:#1E3A8A; --green:#16A34A; --wash:#F8FAFC; }
    html, body, [class*="css"] { font-family: 'Segoe UI', Arial, sans-serif; }
    .stApp { background:var(--wash); color:#0F172A; }
    [data-testid="stSidebar"] { background:#fff; border-right:1px solid #E2E8F0; }
    .block-container { max-width:1200px; padding-top:2rem; padding-bottom:3rem; }
    h1 { color:#0F172A; letter-spacing:-.04em; font-weight:800; }
    h2, h3 { letter-spacing:-.025em; color:#0F172A; }
    .hero { border-radius:24px; padding:3.2rem 3rem; color:white; background:linear-gradient(120deg,#1E3A8A 0%,#2563EB 70%,#3B82F6 100%); box-shadow:0 16px 38px rgba(37,99,235,.16); }
    .hero h1 { color:white; font-size:clamp(2.2rem,4vw,3.55rem); line-height:1.04; margin:.5rem 0 1rem; }
    .hero p { color:#DBEAFE; max-width:720px; font-size:1.08rem; line-height:1.7; }
    .eyebrow { color:#BFDBFE; font-size:.78rem; font-weight:800; letter-spacing:.14em; text-transform:uppercase; }
    .service-card { background:#fff; border:1px solid #E2E8F0; border-radius:18px; padding:1rem; min-height:156px; box-shadow:0 5px 16px rgba(15,23,42,.035); }
    .service-card h3 { font-size:1.05rem; margin:.6rem 0 .4rem; }
    .service-card p { color:#64748B; font-size:.9rem; line-height:1.55; }
    .estimate-box { background:#EFF6FF; border:1px solid #BFDBFE; border-radius:14px; padding:1rem 1.15rem; }
    .policy-box { background:#F0FDF4; border:1px solid #BBF7D0; border-radius:14px; padding:1rem 1.2rem; }
    .muted { color:#64748B; }
    [data-testid="stMetric"] { background:white; border:1px solid #E2E8F0; border-radius:16px; padding:1rem 1.1rem; }
    .booking-id { font-family:ui-monospace, SFMono-Regular, Menlo, monospace; color:#1D4ED8; font-weight:700; }
    div.stButton > button[kind="primary"], div.stFormSubmitButton > button { border-radius:10px; font-weight:700; }
    div.stButton > button { border-radius:10px; }
    [data-testid="stExpander"] { border-color:#E2E8F0; border-radius:12px; background:white; }
    footer { visibility:hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

SERVICE_TEXT = {
    "Roman Urdu": {
        "Electrical Services": (
            "Bijli ki services",
            "Ghar ki wiring, switches, lights aur mehfooz electrical marammat.",
        ),
        "Plumbing Services": (
            "Plumbing services",
            "Leak hotay nal, drains, pipes aur fittings ki marammat.",
        ),
        "AC Repair & Maintenance": (
            "AC marammat aur dekh bhaal",
            "AC maintenance, cooling check aur aam marammat.",
        ),
        "Home Cleaning": (
            "Ghar ki safai",
            "Kamron, kitchen aur living area ki bharosemand safai.",
        ),
        "Appliance Repair": (
            "Gharelu appliances ki marammat",
            "Ghar ke aam appliances ki jaanch aur choti marammat.",
        ),
    }
}

STATUS_TEXT = {
    "Roman Urdu": {
        "Pending": "Pending",
        "Confirmed": "Tasdeeq shuda",
        "Completed": "Mukammal",
        "Cancelled": "Mansookh",
    }
}

ERROR_TEXT = {
    "Roman Urdu": {
        "Complete every required field.": "Tamam zaroori fields bharein.",
        "Enter your email and password.": "Email aur password likhein.",
        "Enter a valid email address.": "Durust email address likhein.",
        "Enter a valid contact number, including country code if needed.": "9 se 15 digits wala durust contact number dein.",
        "Password must contain at least 8 characters.": "Password kam az kam 8 characters ka hona chahiye.",
        "An account with this email already exists.": "Is email par account pehle se mojood hai.",
        "Email or password is incorrect.": "Email ya password ghalat hai.",
        "Customer name or contact number exceeds the allowed length.": "Naam ya contact number bohat lamba hai.",
        "Name must be 100 characters or fewer.": "Naam 100 characters ya is se kam hona chahiye.",
        "Area or job description exceeds the allowed length.": "Ilaqa ya tafseel bohat lambi hai.",
        "The selected service estimate is invalid.": "Service ka andaza durust nahi.",
        "Please select a valid service.": "Meherbani karke durust service chunein.",
        "Select a valid booking status.": "Booking ki durust halat chunein.",
        "Booking ID was not found.": "Booking ID nahi mili.",
        "Booking ID was not found in your booking history.": "Yeh booking ID aap ki history mein nahi mili.",
        "Only pending or confirmed bookings can be cancelled.": "Sirf Pending ya Confirmed booking mansookh ho sakti hai.",
    }
}


def tr(key: str) -> str:
    return TRANSLATIONS[st.session_state.get("language", "English")].get(key, key)


def localized_error(message: str) -> str:
    return ERROR_TEXT.get(st.session_state.get("language", "English"), {}).get(message, message)


def format_status(status: str) -> str:
    return STATUS_TEXT.get(st.session_state.get("language", "English"), {}).get(status, status)


def format_service(service):
    if st.session_state.get("language") == "Roman Urdu":
        return SERVICE_TEXT["Roman Urdu"].get(service.category, (service.category, ""))[0]
    return service.category


def format_category(category: str) -> str:
    if st.session_state.get("language") == "Roman Urdu":
        return SERVICE_TEXT["Roman Urdu"].get(category, (category, ""))[0]
    return category


def format_booking_service(category: str, original_name: str) -> str:
    if st.session_state.get("language") == "Roman Urdu":
        return SERVICE_TEXT["Roman Urdu"].get(category, (original_name, ""))[0]
    return original_name


def setup_session():
    defaults = {"language": "English", "portal": "home", "customer": None, "admin": False}
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def show_service_cards(catalog: ServiceCatalog):
    st.subheader(tr("services"))
    columns = st.columns(3)
    for index, service in enumerate(catalog.all_services()):
        with columns[index % 3]:
            image_path = IMAGE_DIR / service.image
            if image_path.is_file():
                st.image(str(image_path), use_container_width=True)
            else:
                st.info(f"🛠️ {tr('no_image')}")
            service_name, description = service.name, service.description
            if st.session_state.language == "Roman Urdu":
                service_name, description = SERVICE_TEXT["Roman Urdu"][service.category]
            st.markdown(
                f"""
                <div class="service-card">
                  <h3>{format_service(service)}</h3>
                  <p>{service_name}. {description}</p>
                  <strong>PKR {service.minimum_price:,} – {service.maximum_price:,}</strong>
                </div>
                """,
                unsafe_allow_html=True,
            )
        if index % 3 == 2 and index < len(catalog.all_services()) - 1:
            columns = st.columns(3)


def render_home(catalog: ServiceCatalog):
    st.markdown(
        f"""
        <section class="hero">
          <div class="eyebrow">{tr('app_name')} &nbsp;·&nbsp; {tr('tagline')}</div>
          <h1>{tr('welcome')}</h1>
          <p>{tr('hero_copy')}</p>
        </section>
        """,
        unsafe_allow_html=True,
    )
    st.write("")
    st.button(
        tr("customer_sign_in"),
        type="primary",
        key="home_customer",
        on_click=open_customer_portal,
    )
    show_service_cards(catalog)
    st.info(tr("estimate_note"), icon="ℹ️")
    st.markdown(f"### {tr('how_it_works')}")
    steps = st.columns(4)
    for column, key, icon in zip(
        steps,
        ("step_one", "step_two", "step_three", "step_four"),
        ("01", "02", "03", "04"),
    ):
        with column:
            st.markdown(f"**{icon}**")
            st.write(tr(key))
    st.markdown(
        f'<div class="policy-box"><strong>{tr("cancellation_policy")}</strong><br>{tr("policy_copy")}</div>',
        unsafe_allow_html=True,
    )
    st.caption(tr("footer"))


def open_customer_portal():
    st.session_state.portal = "customer_portal"


def render_customer_auth(auth: AuthenticationManager):
    st.title(tr("customer_title"))
    login_tab, register_tab = st.tabs([tr("login"), tr("register")])
    with login_tab:
        with st.form("customer_login"):
            email = st.text_input(tr("email"), autocomplete="email")
            password = st.text_input(tr("password"), type="password", autocomplete="current-password")
            submitted = st.form_submit_button(tr("sign_in"), type="primary", use_container_width=True)
        if submitted:
            try:
                st.session_state.customer = auth.login(email, password)
                st.success(tr("login_success"))
                st.rerun()
            except AuthenticationError as exc:
                st.error(localized_error(str(exc)))
            except StorageError as exc:
                st.error(f"{tr('storage_error')} {exc}")
    with register_tab:
        with st.form("customer_registration"):
            name = st.text_input(tr("full_name"), max_chars=100)
            email = st.text_input(tr("email"), autocomplete="email")
            contact = st.text_input(tr("contact"), max_chars=25, placeholder="+92 300 1234567")
            password = st.text_input(
                tr("password"),
                type="password",
                help="At least 8 characters." if st.session_state.language == "English" else "Kam az kam 8 characters.",
            )
            confirmation = st.text_input(tr("confirm_password"), type="password")
            submitted = st.form_submit_button(tr("create_account"), type="primary", use_container_width=True)
        if submitted:
            if password != confirmation:
                st.error("Passwords do not match." if st.session_state.language == "English" else "Passwords aik jaisay nahi.")
            else:
                try:
                    st.session_state.customer = auth.register(name, email, contact, password)
                    st.success(tr("registration_success"))
                    st.rerun()
                except AuthenticationError as exc:
                    st.error(localized_error(str(exc)))
                except StorageError as exc:
                    st.error(f"{tr('storage_error')} {exc}")


def show_booking(booking):
    with st.expander(
        f"{booking.booking_id}  ·  {format_category(booking.service_category)}  ·  {format_status(booking.status)}"
    ):
        first, second = st.columns(2)
        with first:
            st.write(f"**{tr('date')}:** {booking.booking_date.replace('T', ' ')[:16]}")
            st.write(f"**{tr('service_label')}:** {format_booking_service(booking.service_category, booking.service_name)}")
            st.write(f"**{tr('name')}:** {booking.customer_name}")
            st.write(f"**{tr('contact')}:** {booking.contact_number}")
        with second:
            st.write(f"**{tr('area_label')}:** {booking.area}")
            st.write(f"**{tr('description')}:** {booking.job_description}")
            st.write(f"**{tr('price')}:** PKR {booking.minimum_estimate:,} – {booking.maximum_estimate:,}")
            st.write(f"**{tr('cancellation_fee')}:** PKR {booking.cancellation_fee:,}")
        if booking.status in ("Pending", "Confirmed"):
            if st.button(
                tr("cancel_booking"),
                key=f"cancel_{booking.booking_id}",
                type="secondary",
            ):
                try:
                    booking_manager = st.session_state.booking_manager
                    booking_manager.cancel_customer_booking(
                        booking.booking_id, st.session_state.customer.customer_id
                    )
                    st.success(tr("cancel_success"))
                    st.rerun()
                except (ValueError, StorageError) as exc:
                    st.error(localized_error(str(exc)))


def render_customer_dashboard(catalog: ServiceCatalog, calculator: CostCalculator):
    customer = st.session_state.customer
    st.title(tr("customer_title"))
    st.caption(f"{tr('signed_in_as')}: {customer.name} · {customer.email}")
    st.markdown(f"### {tr('booking_title')}")
    services = catalog.all_services()
    category = st.selectbox(
        tr("service"),
        [service.category for service in services],
        format_func=lambda value: format_service(catalog.get(value)),
    )
    selected = catalog.get(category)
    if selected is None:
        st.error(tr("invalid_service"))
        return
    min_price, max_price = calculator.estimate(selected)
    image_path = IMAGE_DIR / selected.image
    if image_path.is_file():
        st.image(
            str(image_path),
            use_container_width=True,
            caption=tr("service_details"),
        )
    else:
        st.info(f"🛠️ {tr('no_image')}")
    service_copy = selected.description
    if st.session_state.language == "Roman Urdu":
        service_copy = SERVICE_TEXT["Roman Urdu"][selected.category][1]
    st.write(service_copy)
    st.markdown(
        f'<div class="estimate-box"><strong>{tr("estimate")}: PKR {min_price:,} – PKR {max_price:,}</strong><br>{tr("estimate_disclaimer")}<br>{tr("cancellation_fee")}: PKR {BookingManager.CANCELLATION_FEE:,}</div>',
        unsafe_allow_html=True,
    )
    with st.form("new_booking"):
        name = st.text_input(tr("customer_name"), value=customer.name, max_chars=100)
        contact = st.text_input(tr("contact"), value=customer.contact_number, max_chars=25)
        area = st.text_input(tr("area"), max_chars=100)
        description = st.text_area(tr("job_description"), max_chars=1000, height=100)
        submitted = st.form_submit_button(tr("confirm_booking"), type="primary")
    if submitted:
        try:
            if not name.strip() or not contact.strip() or not area.strip() or not description.strip():
                raise ValueError(tr("empty_field"))
            if not AuthenticationManager.is_valid_contact(contact):
                raise ValueError(tr("contact_required"))
            booking = st.session_state.booking_manager.create(
                customer,
                selected,
                name,
                contact,
                area,
                description,
                min_price,
                max_price,
            )
            st.success(f"{tr('booking_success')} {booking.booking_id}")
        except (ValueError, StorageError) as exc:
            st.error(localized_error(str(exc)))

    st.markdown(f"### {tr('history')}")
    try:
        bookings = st.session_state.booking_manager.customer_bookings(customer.customer_id)
        if not bookings:
            st.info(tr("no_bookings"))
        for booking in bookings:
            show_booking(booking)
    except StorageError as exc:
        st.error(f"{tr('storage_error')} {exc}")


def render_admin_auth(auth: AuthenticationManager):
    st.title(tr("admin_sign_in"))
    if not auth.admin_is_configured:
        st.warning(tr("admin_setup"))
    with st.form("admin_login"):
        username = st.text_input(tr("admin_username"))
        password = st.text_input(tr("admin_password"), type="password")
        submitted = st.form_submit_button(tr("sign_in"), type="primary")
    if submitted:
        if not auth.admin_is_configured:
            st.error(tr("admin_setup"))
        elif auth.verify_admin(username, password):
            st.session_state.admin = True
            st.success(tr("login_success"))
            st.rerun()
        else:
            st.error(tr("invalid_credentials"))


def render_admin_dashboard(manager: BookingManager):
    st.title(tr("admin_dashboard"))
    try:
        bookings = manager.all_bookings()
    except StorageError as exc:
        st.error(f"{tr('storage_error')} {exc}")
        return
    metrics = st.columns(4)
    for column, label, count in zip(
        metrics,
        ("total_bookings", "pending", "completed", "cancelled"),
        (
            len(bookings),
            sum(booking.status == "Pending" for booking in bookings),
            sum(booking.status == "Completed" for booking in bookings),
            sum(booking.status == "Cancelled" for booking in bookings),
        ),
    ):
        column.metric(tr(label), count)
    st.markdown(f"### {tr('all_bookings')}")
    query = st.text_input(tr("search")).strip().casefold()
    statuses = ["All statuses", *BookingManager.STATUSES]
    selected_status = st.selectbox(
        tr("filter_status"),
        statuses,
        format_func=lambda value: tr("all_statuses") if value == "All statuses" else format_status(value),
    )
    filtered = [
        booking
        for booking in bookings
        if (selected_status == "All statuses" or booking.status == selected_status)
        and (
            not query
            or query in booking.booking_id.casefold()
            or query in booking.customer_name.casefold()
        )
    ]
    if not filtered:
        st.info(tr("no_matching"))
    for booking in filtered:
        with st.expander(
            f"{booking.booking_id}  ·  {booking.customer_name}  ·  {format_category(booking.service_category)}  ·  {format_status(booking.status)}"
        ):
            first, second = st.columns(2)
            with first:
                st.write(f"**{tr('name')}:** {booking.customer_name}")
                st.write(f"**{tr('contact')}:** {booking.contact_number}")
                st.write(f"**{tr('email')}:** {customer_email(booking.customer_id)}")
                st.write(
                    f"**{tr('service_label')}:** "
                    f"{format_booking_service(booking.service_category, booking.service_name)} "
                    f"({format_category(booking.service_category)})"
                )
                st.write(f"**{tr('cancellation_fee')}:** PKR {booking.cancellation_fee:,}")
            with second:
                st.write(f"**{tr('area_label')}:** {booking.area}")
                st.write(f"**{tr('description')}:** {booking.job_description}")
                st.write(f"**{tr('price')}:** PKR {booking.minimum_estimate:,} – {booking.maximum_estimate:,}")
                st.write(f"**{tr('date')}:** {booking.booking_date.replace('T', ' ')[:16]}")
            with st.form(f"status_form_{booking.booking_id}"):
                new_status = st.selectbox(
                    tr("update_status"),
                    BookingManager.STATUSES,
                    index=BookingManager.STATUSES.index(booking.status),
                    key=f"status_{booking.booking_id}",
                )
                submitted = st.form_submit_button(tr("save_status"))
            if submitted:
                try:
                    manager.update_status(booking.booking_id, new_status)
                    st.success(tr("status_updated"))
                    st.rerun()
                except (ValueError, StorageError) as exc:
                    st.error(localized_error(str(exc)))


def customer_email(customer_id: str) -> str:
    try:
        for record in st.session_state.storage.get_customers():
            if record["customer_id"] == customer_id:
                return record["email"]
    except StorageError as exc:
        return f"Unavailable ({exc})"
    return "—"


def main():
    setup_session()
    try:
        storage = CSVStorage()
    except StorageError as exc:
        st.error(f"{tr('storage_error')} {exc}")
        st.stop()
    auth = AuthenticationManager(storage)
    catalog = ServiceCatalog()
    calculator = CostCalculator()
    manager = BookingManager(storage)
    st.session_state.storage = storage
    st.session_state.booking_manager = manager

    with st.sidebar:
        st.markdown(f"## 🏠 {APP_NAME}")
        st.caption(tr("tagline"))
        language = st.selectbox(
            tr("language"), ["English", "Roman Urdu"], key="language"
        )
        pages = ["home", "customer_portal", "admin_portal"]
        portal = st.radio(
            tr("portal"),
            pages,
            format_func=lambda page: tr(page),
            key="portal",
        )
        if st.session_state.customer:
            st.success(f"{tr('signed_in_as')} {st.session_state.customer.name}")
            if st.button(tr("log_out"), key="customer_logout", use_container_width=True):
                st.session_state.customer = None
                st.rerun()
        if st.session_state.admin:
            st.success(tr("admin_sign_in"))
            if st.button(tr("log_out"), key="admin_logout", use_container_width=True):
                st.session_state.admin = False
                st.rerun()

    if portal == "home":
        render_home(catalog)
    elif portal == "customer_portal":
        if st.session_state.customer:
            render_customer_dashboard(catalog, calculator)
        else:
            render_customer_auth(auth)
    elif portal == "admin_portal":
        if st.session_state.admin:
            render_admin_dashboard(manager)
        else:
            render_admin_auth(auth)


if __name__ == "__main__":
    main()
