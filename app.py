import streamlit as st

from datetime import date

from gemini_chat import (
    create_chat,
    send_message
)

from lead_manager import (
    extract_lead
)

from excel_manager import (
    save_lead,
    get_all_leads
)

from calendar_manager import (
    get_calendar_service,
    get_available_hours,
    create_appointment
)


# ==================================================
# تنظیمات صفحه
# ==================================================

st.set_page_config(
    page_title="Dental AI Assistant",
    page_icon="🦷",
    layout="wide"
)


# ==================================================
# عنوان
# ==================================================

st.title(
    "🦷 دستیار هوشمند کلینیک دندانپزشکی"
)

st.caption(
    "Gemini AI + Lead Management + Google Calendar"
)


# ==================================================
# Session State
# ==================================================

if "page" not in st.session_state:

    st.session_state.page = "home"


if "chat" not in st.session_state:

    st.session_state.chat = create_chat()


if "messages" not in st.session_state:

    st.session_state.messages = []


if "conversation_text" not in st.session_state:

    st.session_state.conversation_text = ""


# ==================================================
# منوی کناری
# ==================================================

st.sidebar.title(
    "📌 منوی برنامه"
)


# --------------------------------------------------
# دکمه چت
# --------------------------------------------------

if st.sidebar.button(
    "💬 چت با هوش مصنوعی",
    use_container_width=True
):

    st.session_state.page = "chat"


# --------------------------------------------------
# دکمه رزرو نوبت
# --------------------------------------------------

if st.sidebar.button(
    "📅 رزرو نوبت",
    use_container_width=True
):

    st.session_state.page = "appointment"


# --------------------------------------------------
# دکمه مشتریان
# --------------------------------------------------

if st.sidebar.button(
    "👥 مشتریان / Lead ها",
    use_container_width=True
):

    st.session_state.page = "leads"


# --------------------------------------------------
# دکمه خانه
# --------------------------------------------------

if st.sidebar.button(
    "🏠 صفحه اصلی",
    use_container_width=True
):

    st.session_state.page = "home"


st.sidebar.divider()

st.sidebar.info(
    "سیستم هوشمند مدیریت کلینیک"
)


# ==================================================
# صفحه اصلی
# ==================================================

if st.session_state.page == "home":

    st.header(
        "🏠 داشبورد اصلی"
    )

    st.write(
        "به سیستم هوشمند مدیریت کلینیک خوش آمدید."
    )

    st.write(
        "از منوی سمت چپ یکی از بخش‌ها را انتخاب کنید."
    )

    st.divider()

    col1, col2, col3 = st.columns(3)

    # ----------------------------------------------
    # چت
    # ----------------------------------------------

    with col1:

        if st.button(
            "💬 چت با AI",
            use_container_width=True
        ):

            st.session_state.page = "chat"

            st.rerun()

    # ----------------------------------------------
    # نوبت
    # ----------------------------------------------

    with col2:

        if st.button(
            "📅 رزرو نوبت",
            use_container_width=True
        ):

            st.session_state.page = "appointment"

            st.rerun()

    # ----------------------------------------------
    # Lead
    # ----------------------------------------------

    with col3:

        if st.button(
            "👥 مشاهده Lead ها",
            use_container_width=True
        ):

            st.session_state.page = "leads"

            st.rerun()


# ==================================================
# صفحه چت
# ==================================================

elif st.session_state.page == "chat":

    st.header(
        "💬 گفت‌وگو با هوش مصنوعی"
    )

    st.write(
        "سلام 👋 چطور می‌توانم کمکتان کنم؟"
    )

    # ----------------------------------------------
    # نمایش پیام‌های قبلی
    # ----------------------------------------------

    for message in st.session_state.messages:

        with st.chat_message(
            message["role"]
        ):

            st.markdown(
                message["content"]
            )

    # ----------------------------------------------
    # دریافت پیام
    # ----------------------------------------------

    user_input = st.chat_input(
        "پیام خود را بنویسید..."
    )

    if user_input:

        # ذخیره پیام کاربر
        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        # ذخیره مکالمه
        st.session_state.conversation_text += (
            f"\nمشتری: {user_input}\n"
        )

        # نمایش پیام
        with st.chat_message("user"):

            st.markdown(
                user_input
            )

        # ------------------------------------------
        # ارسال به Gemini
        # ------------------------------------------

        try:

            answer = send_message(
                st.session_state.chat,
                user_input
            )

        except Exception as e:

            answer = (
                "متأسفانه در ارتباط با Gemini "
                "مشکلی ایجاد شد.\n\n"
                f"خطا: {e}"
            )

        # ------------------------------------------
        # نمایش پاسخ
        # ------------------------------------------

        with st.chat_message(
            "assistant"
        ):

            st.markdown(
                answer
            )

        # ذخیره پاسخ
        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

        st.session_state.conversation_text += (
            f"\nدستیار: {answer}\n"
        )

    st.divider()

    # ==================================================
    # استخراج Lead
    # ==================================================

    if st.button(
        "👤 استخراج اطلاعات مشتری",
        use_container_width=True
    ):

        if not st.session_state.conversation_text.strip():

            st.warning(
                "هنوز مکالمه‌ای وجود ندارد."
            )

        else:

            try:

                lead = extract_lead(
                    st.session_state.conversation_text
                )

                st.subheader(
                    "📋 اطلاعات مشتری"
                )

                col1, col2 = st.columns(2)

                with col1:

                    st.write(
                        f"**نام:** "
                        f"{lead.name or '-'}"
                    )

                    st.write(
                        f"**شماره تماس:** "
                        f"{lead.phone or '-'}"
                    )

                    st.write(
                        f"**ایمیل:** "
                        f"{lead.email or '-'}"
                    )

                with col2:

                    st.write(
                        f"**نوع خدمت:** "
                        f"{lead.service or '-'}"
                    )

                    st.write(
                        f"**نیاز مشتری:** "
                        f"{lead.need or '-'}"
                    )

                    st.write(
                        f"**تاریخ موردنظر:** "
                        f"{lead.preferred_date or '-'}"
                    )

                st.info(
                    "لطفاً اطلاعات را بررسی کنید. "
                    "در صورت صحیح بودن، ذخیره کنید."
                )

                # ----------------------------------
                # ذخیره در Excel
                # ----------------------------------

                if st.button(
                    "💾 ذخیره Lead در Excel"
                ):

                    save_lead(
                        lead
                    )

                    st.success(
                        "اطلاعات با موفقیت در Excel ذخیره شد. ✅"
                    )

            except Exception as e:

                st.error(
                    f"خطا در استخراج اطلاعات: {e}"
                )


# ==================================================
# صفحه رزرو نوبت
# ==================================================

elif st.session_state.page == "appointment":

    st.header(
        "📅 رزرو نوبت"
    )

    # ----------------------------------------------
    # اطلاعات بیمار
    # ----------------------------------------------

    patient_name = st.text_input(
        "👤 نام و نام خانوادگی"
    )

    phone_number = st.text_input(
        "📱 شماره تماس"
    )

    appointment_type = st.selectbox(
        "🦷 نوع نوبت",
        [
            "معاینه",
            "مشاوره",
            "جرم‌گیری",
            "ترمیم",
            "ارتودنسی",
            "سایر"
        ]
    )

    # ----------------------------------------------
    # تاریخ
    # ----------------------------------------------

    selected_date = st.date_input(
        "📅 تاریخ نوبت",
        min_value=date.today()
    )

    date_string = selected_date.strftime(
        "%Y-%m-%d"
    )

    # ----------------------------------------------
    # بررسی ساعت‌های آزاد
    # ----------------------------------------------

    if st.button(
        "🔍 بررسی ساعت‌های آزاد",
        use_container_width=True
    ):

        try:

            service = get_calendar_service()

            available_hours = get_available_hours(
                service,
                "primary",
                date_string
            )

            if not available_hours:

                st.warning(
                    "در این تاریخ ساعت آزادی وجود ندارد."
                )

            else:

                st.session_state.available_hours = (
                    available_hours
                )

                st.success(
                    "ساعت‌های آزاد پیدا شدند. ✅"
                )

        except Exception as e:

            st.error(
                "خطا در اتصال به Google Calendar:\n"
                f"{e}"
            )

    # ----------------------------------------------
    # نمایش ساعت‌های آزاد
    # ----------------------------------------------

    if "available_hours" in st.session_state:

        available_hours = (
            st.session_state.available_hours
        )

        selected_time = st.selectbox(
            "⏰ انتخاب ساعت",
            available_hours
        )

        # ------------------------------------------
        # ثبت نهایی
        # ------------------------------------------

        if st.button(
            "✅ ثبت نوبت",
            use_container_width=True
        ):

            if not patient_name.strip():

                st.warning(
                    "لطفاً نام بیمار را وارد کنید."
                )

            elif not phone_number.strip():

                st.warning(
                    "لطفاً شماره تماس را وارد کنید."
                )

            else:

                try:

                    service = get_calendar_service()

                    result = create_appointment(
                        service=service,
                        calendar_id="primary",
                        date_string=date_string,
                        time_string=selected_time,
                        patient_name=patient_name,
                        phone_number=phone_number,
                        appointment_type=appointment_type
                    )

                    if result:

                        st.success(
                            "نوبت با موفقیت در "
                            "Google Calendar ثبت شد. 🎉"
                        )

                        st.session_state.pop(
                            "available_hours",
                            None
                        )

                    else:

                        st.error(
                            "این ساعت دیگر آزاد نیست. ❌"
                        )

                except Exception as e:

                    st.error(
                        f"خطا در ثبت نوبت:\n{e}"
                    )


# ==================================================
# صفحه Lead ها
# ==================================================

elif st.session_state.page == "leads":

    st.header(
        "👥 مشتریان / Lead ها"
    )

    try:

        rows = get_all_leads()

        if len(rows) <= 1:

            st.info(
                "هنوز هیچ Lead ای ثبت نشده است."
            )

        else:

            headers = rows[0]

            data = rows[1:]

            st.dataframe(
                data,
                use_container_width=True,
                hide_index=True
            )

    except Exception as e:

        st.error(
            f"خطا در خواندن فایل Excel:\n{e}"
        )
      import os.path

from datetime import datetime, timedelta

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


# ==================================================
# دسترسی Google Calendar
# ==================================================

SCOPES = [
    "https://www.googleapis.com/auth/calendar"
]


# ==================================================
# اتصال به Google Calendar
# ==================================================

def get_calendar_service():

    creds = None

    # اگر قبلاً وارد Google شده باشیم
    if os.path.exists("token.json"):

        creds = Credentials.from_authorized_user_file(
            "token.json",
            SCOPES
        )

    # اگر اعتبار وجود نداشته باشد
    if not creds or not creds.valid:

        # تمدید Token
        if (
            creds
            and creds.expired
            and creds.refresh_token
        ):

            creds.refresh(
                Request()
            )

        else:

            # باز کردن صفحه ورود Google
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json",
                SCOPES
            )

            creds = flow.run_local_server(
                port=0
            )

        # ذخیره Token
        with open(
            "token.json",
            "w"
        ) as token:

            token.write(
                creds.to_json()
            )

    # ساخت Calendar Service
    service = build(
        "calendar",
        "v3",
        credentials=creds
    )

    return service


# ==================================================
# دریافت رویدادهای یک بازه زمانی
# ==================================================

def get_events(
    service,
    calendar_id,
    time_min,
    time_max
):

    events_result = service.events().list(
        calendarId=calendar_id,
        timeMin=time_min,
        timeMax=time_max,
        singleEvents=True,
        orderBy="startTime"
    ).execute()

    events = events_result.get(
        "items",
        []
    )

    return events


# ==================================================
# بررسی جمعه بودن تاریخ
# ==================================================

def is_friday(date_string):

    date = datetime.strptime(
        date_string,
        "%Y-%m-%d"
    )

    return date.weekday() == 4


# ==================================================
# ساعت کاری کلینیک
# ==================================================

def get_working_hours(date_string):

    date = datetime.strptime(
        date_string,
        "%Y-%m-%d"
    )

    weekday = date.weekday()

    # جمعه
    if weekday == 4:

        return None

    # پنجشنبه
    elif weekday == 3:

        return (
            "10:00",
            "17:00"
        )

    # شنبه تا چهارشنبه
    else:

        return (
            "10:00",
            "20:00"
        )


# ==================================================
# پیدا کردن ساعت‌های آزاد
# ==================================================

def get_available_hours(
    service,
    calendar_id,
    date_string
):

    working_hours = get_working_hours(
        date_string
    )

    # اگر تعطیل باشد
    if working_hours is None:

        return []

    start_time, end_time = working_hours

    # شروع بازه
    time_min = (
        date_string
        + "T00:00:00+03:30"
    )

    # تبدیل تاریخ
    date = datetime.strptime(
        date_string,
        "%Y-%m-%d"
    )

    # روز بعد
    next_day = date + timedelta(
        days=1
    )

    # پایان بازه
    time_max = next_day.strftime(
        "%Y-%m-%dT00:00:00+03:30"
    )

    # دریافت رویدادها
    events = get_events(
        service,
        calendar_id,
        time_min,
        time_max
    )

    # ساعت‌های رزروشده
    booked_hours = set()

    for event in events:

        start = event.get(
            "start",
            {}
        )

        event_start = start.get(
            "dateTime"
        )

        if event_start:

            event_datetime = datetime.fromisoformat(
                event_start
            )

            booked_hours.add(
                event_datetime.strftime(
                    "%H:%M"
                )
            )

    # شروع ساعت کاری
    start_datetime = datetime.strptime(
        date_string
        + " "
        + start_time,
        "%Y-%m-%d %H:%M"
    )

    # پایان ساعت کاری
    end_datetime = datetime.strptime(
        date_string
        + " "
        + end_time,
        "%Y-%m-%d %H:%M"
    )

    # لیست ساعت‌های آزاد
    available_hours = []

    current_time = start_datetime

    while current_time < end_datetime:

        current_hour = current_time.strftime(
            "%H:%M"
        )

        if current_hour not in booked_hours:

            available_hours.append(
                current_hour
            )

        current_time += timedelta(
            hours=1
        )

    return available_hours


# ==================================================
# ثبت نوبت
# ==================================================

def create_appointment(
    service,
    calendar_id,
    date_string,
    time_string,
    patient_name,
    phone_number,
    appointment_type="معاینه"
):

    # بررسی ساعت‌های آزاد
    available_hours = get_available_hours(
        service,
        calendar_id,
        date_string
    )

    # اگر ساعت آزاد نباشد
    if time_string not in available_hours:

        return False

    # زمان شروع
    start_datetime = datetime.strptime(
        date_string
        + " "
        + time_string,
        "%Y-%m-%d %H:%M"
    )

    # هر نوبت یک ساعت
    end_datetime = (
        start_datetime
        + timedelta(hours=1)
    )

    # ساخت Event
    event = {

        "summary": (
            f"{appointment_type} - "
            f"{patient_name}"
        ),

        "description": (
            f"نام بیمار: {patient_name}\n"
            f"شماره تماس: {phone_number}\n"
            f"نوع نوبت: {appointment_type}"
        ),

        "start": {
            "dateTime": start_datetime.isoformat(),
            "timeZone": "Asia/Tehran"
        },

        "end": {
            "dateTime": end_datetime.isoformat(),
            "timeZone": "Asia/Tehran"
        }
    }

    # ثبت Event
    service.events().insert(
        calendarId=calendar_id,
        body=event
    ).execute()

    return True
import os

from openpyxl import Workbook, load_workbook


# ==================================================
# نام فایل Excel
# ==================================================

FILE_NAME = "leads.xlsx"


# ==================================================
# ساخت Excel در صورت نبودن
# ==================================================

def create_excel_if_needed():

    if not os.path.exists(FILE_NAME):

        workbook = Workbook()

        sheet = workbook.active

        sheet.title = "Leads"

        sheet.append([
            "نام",
            "شماره تماس",
            "ایمیل",
            "نوع خدمت",
            "نیاز مشتری",
            "تاریخ موردنظر",
            "ساعت نوبت"
        ])

        workbook.save(
            FILE_NAME
        )


# ==================================================
# ذخیره Lead
# ==================================================

def save_lead(lead):

    create_excel_if_needed()

    workbook = load_workbook(
        FILE_NAME
    )

    sheet = workbook.active

    sheet.append([
        lead.name or "",
        lead.phone or "",
        lead.email or "",
        lead.service or "",
        lead.need or "",
        lead.preferred_date or "",
        lead.time or""
    ])

    workbook.save(
        FILE_NAME
    )


# ==================================================
# خواندن Leadها
# ==================================================

def get_all_leads():

    create_excel_if_needed()

    workbook = load_workbook(
        FILE_NAME,
        data_only=True
    )

    sheet = workbook.active

    rows = list(
        sheet.iter_rows(
            values_only=True
        )
    )

    return rows
  import os

from dotenv import load_dotenv
from google import genai


# ==================================================
# خواندن فایل .env
# ==================================================

load_dotenv()


# ==================================================
# دریافت API Key
# ==================================================

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY در فایل .env پیدا نشد."
    )


# ==================================================
# ساخت Client
# ==================================================

client = genai.Client(
    api_key=API_KEY
)


# ==================================================
# مدل Gemini
# ==================================================

MODEL_NAME = "gemini-3.6-flash"


# ==================================================
# دستور اصلی چت‌بات
# ==================================================

SYSTEM_PROMPT = """
تو یک دستیار هوشمند برای یک کلینیک دندانپزشکی هستی.

وظایف تو:

1. با مشتری به زبان فارسی و محترمانه صحبت کن.
2. به سوالات مشتری درباره خدمات کلینیک پاسخ بده.
3. در صورت نیاز اطلاعات مربوط به نوبت‌دهی را توضیح بده.
4. برای ثبت Lead، اطلاعات مشتری را با اطلاع خود او جمع‌آوری کن.
5. اطلاعات شخصی را بدون اطلاع کاربر جمع‌آوری نکن.
6. اطلاعات مهم موردنیاز می‌تواند شامل موارد زیر باشد:
   - نام
   - شماره تماس
   - ایمیل
   - نوع خدمت
   - نیاز مشتری
   - تاریخ موردنظر
7. سوالات را طبیعی و مرحله‌به‌مرحله بپرس.
8. اگر مشتری اطلاعاتی را قبلاً گفته است، دوباره همان سوال را نپرس.
9. اطلاعات پزشکی حساس را فقط در حد لازم برای هماهنگی نوبت دریافت کن.
10. اگر مشتری درخواست رزرو نوبت داشت، او را به بخش رزرو نوبت هدایت کن.

لحن:
محترمانه، دوستانه و حرفه‌ای.
"""


# ==================================================
# ایجاد Chat
# ==================================================

def create_chat():

    chat = client.chats.create(
        model=MODEL_NAME
    )

    return chat


# ==================================================
# ارسال پیام به Gemini
# ==================================================

def send_message(chat, message):

    response = chat.send_message(
        message
    )

    return response.text
  from typing import Optional

from pydantic import BaseModel, Field

from gemini_chat import client, MODEL_NAME


# ==================================================
# ساختار اطلاعات Lead
# ==================================================

class Lead(BaseModel):

    name: Optional[str] = Field(
        default=None,
        description="نام مشتری"
    )

    phone: Optional[str] = Field(
        default=None,
        description="شماره تماس مشتری"
    )

    email: Optional[str] = Field(
        default=None,
        description="ایمیل مشتری"
    )

    service: Optional[str] = Field(
        default=None,
        description="نوع خدمت موردنظر مشتری"
    )

    need: Optional[str] = Field(
        default=None,
        description="نیاز یا توضیحات مشتری"
    )

    preferred_date: Optional[str] = Field(
        default=None,
        description="تاریخ موردنظر مشتری"
    )


# ==================================================
# استخراج اطلاعات Lead از مکالمه
# ==================================================

def extract_lead(conversation):

    prompt = f"""
از مکالمه زیر اطلاعات Lead را استخراج کن.

فقط اطلاعاتی را قرار بده که مشتری واقعاً در مکالمه گفته است.

اگر اطلاعاتی وجود ندارد مقدار آن را null قرار بده.

اطلاعات موردنظر:

- name
- phone
- email
- service
- need
- preferred_date

مکالمه:

{conversation}
"""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": Lead,
        }
    )

    lead = Lead.model_validate_json(
        response.text
    )

    return lead
  import asyncio
import logging
import os
from datetime import datetime, timedelta

from dotenv import load_dotenv

from google import genai
from google.genai import types

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

from telegram.error import TimedOut, NetworkError
from telegram.request import HTTPXRequest

from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

from calendar_manager import (
    get_calendar_service,
    get_available_hours,
    create_appointment,
)

from lead_manager import (
    extract_lead,
)

from excel_manager import (
    save_lead,
)


# ============================================================
# 1. تنظیم Logging
# ============================================================

logging.basicConfig(
    format=(
        "%(asctime)s - "
        "%(name)s - "
        "%(levelname)s - "
        "%(message)s"
    ),
    level=logging.INFO,
)

logger = logging.getLogger(__name__)


# ============================================================
# 2. خواندن تنظیمات از .env
# ============================================================

load_dotenv()


TELEGRAM_BOT_TOKEN = os.getenv(
    "TELEGRAM_BOT_TOKEN"
)

GEMINI_API_KEY = os.getenv(
    "GEMINI_API_KEY"
)

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.6-flash"
)


# ============================================================
# 3. بررسی کلیدها
# ============================================================

if not TELEGRAM_BOT_TOKEN:
    raise ValueError(
        "TELEGRAM_BOT_TOKEN در فایل .env پیدا نشد."
    )


if not GEMINI_API_KEY:
    raise ValueError(
        "GEMINI_API_KEY در فایل .env پیدا نشد."
    )


# ============================================================
# 4. ساخت Gemini Client
# ============================================================

gemini_client = genai.Client(
    api_key=GEMINI_API_KEY
)


# ============================================================
# 5. تنظیمات هوش مصنوعی
# ============================================================

SYSTEM_PROMPT = """
تو دستیار هوشمند کلینیک دندان‌پزشکی «لبخند» هستی.

وظایف تو:

1. با مراجعه‌کننده به زبان فارسی صحبت کن.
2. لحن تو محترمانه، صمیمی و حرفه‌ای باشد.
3. پاسخ‌ها کوتاه و مفید باشند.
4. درباره خدمات عمومی دندان‌پزشکی توضیح بده.
5. در مورد نوبت‌دهی راهنمایی کن.
6. اگر کاربر درخواست نوبت داشت، او را به بخش «دریافت نوبت» راهنمایی کن.
7. برای ثبت Lead، اطلاعات مشتری را فقط با اطلاع و همکاری خودش دریافت کن.
8. اطلاعات موردنیاز می‌تواند شامل:
   - نام
   - شماره تماس
   - ایمیل
   - نوع خدمت
   - نیاز مشتری
   - تاریخ موردنظر
   باشد.
9. اگر مشتری اطلاعاتی را قبلاً گفته، دوباره همان سؤال را نپرس.
10. تو پزشک نیستی.
11. تشخیص قطعی پزشکی نده.
12. داروی خاص یا دوز دارو تجویز نکن.
13. در موارد درد شدید یا شرایط اورژانسی، توصیه کن فرد سریعاً
    با پزشک یا مرکز درمانی مناسب تماس بگیرد.
14. اطلاعات مشتری را مخفیانه جمع‌آوری نکن.
"""


# ============================================================
# 6. اطلاعات کاربران
# ============================================================

user_chats = {}

user_conversations = {}


# ============================================================
# 7. ساخت Chat برای هر کاربر
# ============================================================

async def create_user_chat():

    chat = await gemini_client.aio.chats.create(

        model=GEMINI_MODEL,

        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.7,
        )
    )

    return chat


# ============================================================
# 8. ارسال امن پیام به Telegram
# ============================================================

async def safe_reply(
    message,
    text,
    reply_markup=None,
    attempts=3
):

    for attempt in range(attempts):

        try:

            return await message.reply_text(
                text,
                reply_markup=reply_markup
            )

        except (TimedOut, NetworkError) as e:

            logger.warning(
                "Telegram send failed "
                "(attempt %s/%s): %s",
                attempt + 1,
                attempts,
                e
            )

            if attempt < attempts - 1:

                await asyncio.sleep(
                    2 * (attempt + 1)
                )

            else:

                logger.exception(
                    "Telegram message could not be sent."
                )

        except Exception:

            logger.exception(
                "Unexpected Telegram send error."
            )

            return None

    return None


# ============================================================
# 9. پاسخ امن به Callback Query
# ============================================================

async def safe_query_answer(
    query,
    attempts=3
):

    for attempt in range(attempts):

        try:

            await query.answer()

            return True

        except (TimedOut, NetworkError) as e:

            logger.warning(
                "Telegram callback answer failed "
                "(attempt %s/%s): %s",
                attempt + 1,
                attempts,
                e
            )

            if attempt < attempts - 1:

                await asyncio.sleep(
                    2 * (attempt + 1)
                )

        except Exception:

            logger.exception(
                "Unexpected callback answer error."
            )

            return False

    return False


# ============================================================
# 10. منوی اصلی
# ============================================================

def get_main_keyboard():

    keyboard = [

        [
            InlineKeyboardButton(
                "📅 دریافت نوبت",
                callback_data="get_appointment"
            )
        ],

        [
            InlineKeyboardButton(
                "❓ مشاوره با Gemini",
                callback_data="ai_consult"
            )
        ],

        [
            InlineKeyboardButton(
                "👤 ثبت اطلاعات تماس",
                callback_data="save_lead"
            )
        ],

        [
            InlineKeyboardButton(
                "📞 تماس با کلینیک",
                callback_data="contact_us"
            )
        ],
    ]

    return InlineKeyboardMarkup(
        keyboard
    )


# ============================================================
# 11. دکمه برگشت
# ============================================================

def get_back_keyboard():

    keyboard = [

        [
            InlineKeyboardButton(
                "🏠 منوی اصلی",
                callback_data="main_menu"
            )
        ]

    ]

    return InlineKeyboardMarkup(
        keyboard
    )


# ============================================================
# 12. دستور /start
# ============================================================

async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    chat_id = update.effective_chat.id

    try:

        user_chats[chat_id] = (
            await create_user_chat()
        )

        user_conversations[chat_id] = []

        welcome_text = (
            "سلام 👋\n\n"
            "به کلینیک دندان‌پزشکی «لبخند» خوش آمدید. 🦷✨\n\n"
            "من دستیار هوشمند کلینیک هستم.\n"
            "لطفاً گزینه موردنظر خود را انتخاب کنید:"
        )

        await safe_reply(
            update.message,
            welcome_text,
            reply_markup=get_main_keyboard()
        )

    except Exception:

        logger.exception(
            "Error in /start"
        )

        await safe_reply(
            update.message,
            "متأسفانه هنگام راه‌اندازی بات مشکلی ایجاد شد."
        )


# ============================================================
# 13. پردازش دکمه‌ها
# ============================================================

async def button_click(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    query = update.callback_query

    await safe_query_answer(query)

    if not query.message:
        return

    chat_id = query.message.chat_id


    # ========================================================
    # منوی اصلی
    # ========================================================

    if query.data == "main_menu":

        await safe_reply(

            query.message,

            "🏠 منوی اصلی\n\n"
            "لطفاً گزینه موردنظر را انتخاب کنید:",

            reply_markup=get_main_keyboard()
        )

        return


    # ========================================================
    # مشاوره Gemini
    # ========================================================

    if query.data == "ai_consult":

        await safe_reply(

            query.message,

            "💬 سؤال خود را درباره دندان‌پزشکی بنویسید.\n\n"
            "من سعی می‌کنم راهنمایی عمومی و قابل‌فهمی "
            "ارائه کنم.\n\n"
            "⚠️ توجه: پاسخ من جایگزین تشخیص پزشک نیست.",

            reply_markup=get_back_keyboard()
        )

        return


    # ========================================================
    # دریافت نوبت
    # ========================================================

    if query.data == "get_appointment":

        await safe_reply(
            query.message,
            "⏳ در حال بررسی Google Calendar..."
        )

        tomorrow = (
            datetime.now()
            + timedelta(days=1)
        ).strftime("%Y-%m-%d")

        try:

            service = await asyncio.to_thread(
                get_calendar_service
            )

            hours = await asyncio.to_thread(
                get_available_hours,
                service,
                "primary",
                tomorrow
            )

            if hours:

                hours_text = "\n".join(
                    [
                        f"⏰ {hour}"
                        for hour in hours
                    ]
                )

                message = (

                    f"📅 ساعت‌های آزاد فردا\n"
                    f"{tomorrow}\n\n"
                    f"{hours_text}\n\n"

                    "برای رزرو، پیام زیر را بفرستید:\n\n"

                    "رزرو تاریخ ساعت نام شماره\n\n"

                    "مثال:\n"
                    "رزرو 2026-10-01 15:00 علی 09120000000"
                )

            else:

                message = (
                    f"❌ برای فردا ({tomorrow}) "
                    "ساعت آزادی وجود ندارد."
                )

            await safe_reply(

                query.message,

                message,

                reply_markup=get_back_keyboard()
            )

        except Exception:

            logger.exception(
                "Calendar error"
            )

            await safe_reply(

                query.message,

                "❌ در اتصال به Google Calendar "
                "مشکلی ایجاد شد.\n\n"
                "لطفاً بعداً دوباره تلاش کنید.",

                reply_markup=get_back_keyboard()
            )

        return


    # ========================================================
    # ثبت اطلاعات Lead
    # ========================================================

    if query.data == "save_lead":

        conversation = user_conversations.get(
            chat_id,
            []
        )

        if not conversation:

            await safe_reply(

                query.message,

                "هنوز مکالمه‌ای با شما نداشته‌ام. 😊\n\n"
                "ابتدا با من گفتگو کنید و سپس "
                "اگر مایل بودید اطلاعات تماس خود را "
                "برای پیگیری ذخیره کنید.",

                reply_markup=get_back_keyboard()
            )

            return


        await safe_reply(
            query.message,
            "⏳ در حال آماده‌سازی اطلاعات..."
        )

        try:

            conversation_text = "\n".join(
                conversation
            )

            lead = await asyncio.to_thread(
                extract_lead,
                conversation_text
            )

            lead_text = (

                "👤 اطلاعاتی که از مکالمه "
                "شما آماده شده:\n\n"

                f"نام: {lead.name or 'ثبت نشده'}\n"

                f"شماره تماس: "
                f"{lead.phone or 'ثبت نشده'}\n"

                f"ایمیل: "
                f"{lead.email or 'ثبت نشده'}\n"

                f"نوع خدمت: "
                f"{lead.service or 'ثبت نشده'}\n"

                f"نیاز: "
                f"{lead.need or 'ثبت نشده'}\n"

                f"تاریخ موردنظر: "
                f"{lead.preferred_date or 'ثبت نشده'}\n\n"

                "اگر اطلاعات درست است، "
                "دکمه زیر را بزنید."
            )

            keyboard = [

                [
                    InlineKeyboardButton(
                        "💾 ذخیره اطلاعات",
                        callback_data="confirm_save_lead"
                    )
                ],

                [
                    InlineKeyboardButton(
                        "🏠 منوی اصلی",
                        callback_data="main_menu"
                    )
                ],

            ]

            context.user_data["pending_lead"] = lead

            await safe_reply(

                query.message,

                lead_text,

                reply_markup=InlineKeyboardMarkup(
                    keyboard
                )
            )

        except Exception:

            logger.exception(
                "Lead extraction error"
            )

            await safe_reply(

                query.message,

                "❌ در استخراج اطلاعات مشکلی ایجاد شد.\n"
                "لطفاً دوباره تلاش کنید.",

                reply_markup=get_back_keyboard()
            )

        return


    # ========================================================
    # تأیید ذخیره Lead
    # ========================================================

    if query.data == "confirm_save_lead":

        lead = context.user_data.get(
            "pending_lead"
        )

        if not lead:

            await safe_reply(
                query.message,
                "اطلاعاتی برای ذخیره پیدا نشد."
            )

            return

        try:

            await asyncio.to_thread(
                save_lead,
                lead
            )

            context.user_data.pop(
                "pending_lead",
                None
            )

            await safe_reply(

                query.message,

                "✅ اطلاعات شما با موفقیت ذخیره شد.\n\n"
                "ممنون که اطلاعات تماس خود را "
                "برای پیگیری در اختیار کلینیک قرار دادید. 🌷",

                reply_markup=get_main_keyboard()
            )

        except Exception:

            logger.exception(
                "Excel save error"
            )

            await safe_reply(

                query.message,

                "❌ هنگام ذخیره اطلاعات در Excel "
                "مشکلی ایجاد شد.",

                reply_markup=get_back_keyboard()
            )

        return


    # ========================================================
    # تماس با کلینیک
    # ========================================================

    if query.data == "contact_us":

        await safe_reply(

            query.message,

            "📞 تماس با کلینیک لبخند\n\n"
            "شماره تماس: 021-12345678\n"
            "📍 آدرس: تهران، خیابان ...\n\n"
            "شماره و آدرس را با اطلاعات واقعی "
            "کلینیک جایگزین کنید.",

            reply_markup=get_back_keyboard()
        )

        return


# ============================================================
# 14. پردازش پیام متنی
# ============================================================

async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not update.message:
        return

    if not update.message.text:
        return

    chat_id = update.effective_chat.id

    user_text = update.message.text.strip()

    if not user_text:
        return


    # ========================================================
    # ساخت Chat در صورت نیاز
    # ========================================================

    if chat_id not in user_chats:

        try:

            user_chats[chat_id] = (
                await create_user_chat()
            )

            user_conversations[chat_id] = []

        except Exception:

            logger.exception(
                "Gemini chat creation error"
            )

            await safe_reply(
                update.message,
                "❌ اتصال به هوش مصنوعی برقرار نشد."
            )

            return


    # ========================================================
    # رزرو متنی
    # ========================================================

    if user_text.startswith("رزرو"):

        try:

            parts = user_text.split()

            if len(parts) < 5:

                raise ValueError(
                    "رزرو باید شامل 5 بخش باشد."
                )

            date_str = parts[1]

            time_str = parts[2]

            name = parts[3]

            phone = parts[4]

            datetime.strptime(
                date_str,
                "%Y-%m-%d"
            )

            datetime.strptime(
                time_str,
                "%H:%M"
            )

            await safe_reply(
                update.message,
                "⏳ در حال بررسی نوبت..."
            )

            service = await asyncio.to_thread(
                get_calendar_service
            )

            success = await asyncio.to_thread(

                create_appointment,

                service,
                "primary",
                date_str,
                time_str,
                name,
                phone
            )

            if success:

                await safe_reply(

                    update.message,

                    "✅ نوبت با موفقیت ثبت شد.\n\n"

                    f"👤 نام: {name}\n"
                    f"📅 تاریخ: {date_str}\n"
                    f"⏰ ساعت: {time_str}\n"
                    f"📱 تلفن: {phone}",

                    reply_markup=get_main_keyboard()
                )

            else:

                await safe_reply(

                    update.message,

                    "❌ این ساعت آزاد نیست "
                    "یا قابل رزرو نمی‌باشد.\n\n"
                    "لطفاً از بخش «دریافت نوبت» "
                    "ساعت‌های آزاد را بررسی کنید.",

                    reply_markup=get_main_keyboard()
                )

            return

        except ValueError:

            await safe_reply(

                update.message,

                "❌ فرمت رزرو صحیح نیست.\n\n"

                "فرمت صحیح:\n"
                "رزرو تاریخ ساعت نام شماره\n\n"

                "مثال:\n"
                "رزرو 2026-10-01 15:00 علی 09120000000"
            )

            return

        except Exception:

            logger.exception(
                "Appointment error"
            )

            await safe_reply(

                update.message,

                "❌ هنگام ثبت نوبت مشکلی ایجاد شد.\n"
                "لطفاً دوباره تلاش کنید."
            )

            return


    # ========================================================
    # نمایش وضعیت تایپ
    # ========================================================

    try:

        await context.bot.send_chat_action(
            chat_id=chat_id,
            action="typing"
        )

    except (TimedOut, NetworkError):

        logger.warning(
            "Could not send typing action."
        )

    except Exception:

        logger.exception(
            "Typing action error."
        )


    # ========================================================
    # ارسال پیام به Gemini
    # ========================================================

    try:

        chat = user_chats[chat_id]

        response = await chat.send_message(
            user_text
        )

        answer = response.text

        if not answer:

            answer = (
                "متأسفانه پاسخی از هوش مصنوعی دریافت نشد."
            )


        # ====================================================
        # ذخیره مکالمه
        # ====================================================

        user_conversations.setdefault(
            chat_id,
            []
        )

        user_conversations[chat_id].append(
            f"مشتری: {user_text}"
        )

        user_conversations[chat_id].append(
            f"دستیار: {answer}"
        )


        # ====================================================
        # ارسال پاسخ
        # ====================================================

        await safe_reply(
            update.message,
            answer
        )

    except Exception:

        logger.exception(
            "Gemini response error"
        )

        await safe_reply(

            update.message,

            "❌ متأسفانه در ارتباط با هوش مصنوعی "
            "مشکلی ایجاد شد.\n\n"
            "لطفاً چند لحظه بعد دوباره تلاش کنید."
        )


# ============================================================
# 15. مدیریت خطاهای کلی
# ============================================================

async def error_handler(
    update: object,
    context: ContextTypes.DEFAULT_TYPE
):

    logger.error(
        "Exception while handling update:",
        exc_info=context.error
    )


# ============================================================
# 16. اجرای برنامه
# ============================================================

def main():

    print(
        "\n======================================"
    )

    print(
        "🦷 SMILE CLINIC TELEGRAM BOT"
    )

    print(
        "======================================"
    )

    print(
        "🤖 Gemini: آماده"
    )

    print(
        "📅 Google Calendar: آماده"
    )

    print(
        "📊 Lead / Excel: آماده"
    )

    print(
        "📱 Telegram: در حال اتصال..."
    )

    print(
        "======================================\n"
    )


    # ========================================================
    # تنظیمات اتصال Telegram
    # ========================================================

    telegram_request = HTTPXRequest(

        connect_timeout=30.0,

        read_timeout=30.0,

        write_timeout=30.0,

        pool_timeout=30.0,
    )


    telegram_updates_request = HTTPXRequest(

        connect_timeout=30.0,

        read_timeout=35.0,

        write_timeout=30.0,

        pool_timeout=30.0,
    )


    # ========================================================
    # ساخت Application
    # ========================================================

    application = (
        ApplicationBuilder()

        .token(
            TELEGRAM_BOT_TOKEN
        )

        .request(
            telegram_request
        )

        .get_updates_request(
            telegram_updates_request
        )

        .build()
    )


    # ========================================================
    # Handlerها
    # ========================================================

    application.add_handler(
        CommandHandler(
            "start",
            start
        )
    )


    application.add_handler(
        CallbackQueryHandler(
            button_click
        )
    )


    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )


    application.add_error_handler(
        error_handler
    )


    # ========================================================
    # شروع
    # ========================================================

    print(
        "✅ ربات روشن شد."
    )

    print(
        "حالا در Telegram به ربات پیام بده."
    )

    print(
        "برای توقف: Ctrl + C"
    )


    application.run_polling(
        drop_pending_updates=True
    )


# ============================================================
# 17. شروع برنامه
# ============================================================

if __name__ == "__main__":

    main()
