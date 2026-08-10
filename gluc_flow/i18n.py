from flask import session


LANGUAGES = {"zh": "繁中", "vi": "VI", "en": "EN"}

TRANSLATIONS = {
    "zh": {
        "tagline": "健康數據，安心掌握", "logout": "登出", "disclaimer": "此工具協助紀錄，不取代醫療建議",
        "welcome_back": "歡迎回來", "login_title": "登入血糖日誌", "login_intro": "繼續記錄每天的飲食與血糖變化。",
        "username": "帳號", "password": "密碼", "login": "登入", "first_setup": "首次設定", "setup_title": "建立第一個使用者",
        "setup_intro": "資料只會儲存在這個網站的資料庫中。", "display_name": "姓名", "login_username": "登入帳號",
        "password_hint": "至少 8 個字元", "create_account": "建立並開始使用", "monthly_overview": "每月健康摘要",
        "tracking_title": "血糖追蹤", "tracking_intro": "規律紀錄，就是看見變化的第一步。", "today_record": "今日紀錄",
        "previous_month": "上一個月", "next_month": "下一個月", "year": "年", "month": "月", "day": "日", "weekday": "星期",
        "in_range": "目標範圍內", "above_range": "高於參考值", "threshold": "空腹 ≤ 5.1 · 餐後一小時 ≤ 7.8 mmol/L",
        "date": "日期", "fasting": "空腹血糖", "breakfast": "早餐", "lunch": "午餐", "dinner": "晚餐", "after_hour": "餐後 1 小時",
        "time": "時間", "food": "內容", "notes": "備註", "entry": "第 {number} 次", "no_data": "尚無資料，點此輸入",
        "back_month": "返回月表", "daily_record": "每日紀錄", "form_intro": "不必一次填完，可以在每個時段回來補上資料。",
        "morning_fasting": "晨起空腹", "fasting_help": "起床後、進食前測量", "glucose": "血糖值", "meal_time": "開始用餐時間",
        "what_ate": "吃了什麼", "food_placeholder": "餐點、飲料或份量", "after_meal_glucose": "餐後一小時血糖",
        "glucose_unit": "輸入單位", "glucose_unit_help": "請選擇輸入血糖值時使用的單位；可與首頁顯示單位不同。", "display_glucose_unit": "顯示單位",
        "notes_placeholder": "運動、身體狀況、藥物或其他補充", "cancel": "取消", "save": "儲存今日紀錄",
        "time_period": "輸入時段", "morning": "早上", "noon": "中午", "evening": "晚上", "period_hint": "已依目前時間開啟建議區段，也可以切換到其他時段補填。",
        "export_excel": "下載 Excel", "trend_title": "本月血糖趨勢", "trend_intro": "四個測量時段的每日變化", "no_chart_data": "本月尚無血糖資料",
        "error_title": "這一頁暫時無法顯示", "back_home": "回到首頁", "login_error": "帳號或密碼不正確。",
        "setup_error": "請填寫姓名、帳號，密碼至少需要 8 個字元。", "setup_success": "帳號建立完成，請登入。",
        "saved": "紀錄已儲存。", "csrf_error": "表單已失效，請重新整理後再試。", "invalid_month": "月份格式不正確。",
        "invalid_glucose": "血糖值必須介於 1.0 到 40.0：{value}", "field_too_long": "欄位內容過長：{field}", "unexpected": "發生未預期錯誤。",
    },
    "vi": {
        "tagline": "Dữ liệu sức khỏe, an tâm mỗi ngày", "logout": "Đăng xuất", "disclaimer": "Công cụ hỗ trợ ghi chép, không thay thế tư vấn y tế",
        "welcome_back": "Chào mừng trở lại", "login_title": "Đăng nhập nhật ký đường huyết", "login_intro": "Tiếp tục theo dõi bữa ăn và đường huyết mỗi ngày.",
        "username": "Tài khoản", "password": "Mật khẩu", "login": "Đăng nhập", "first_setup": "Thiết lập lần đầu", "setup_title": "Tạo người dùng đầu tiên",
        "setup_intro": "Dữ liệu chỉ được lưu trong cơ sở dữ liệu của trang này.", "display_name": "Họ tên", "login_username": "Tên đăng nhập",
        "password_hint": "Ít nhất 8 ký tự", "create_account": "Tạo và bắt đầu", "monthly_overview": "Tổng quan sức khỏe tháng",
        "tracking_title": "Theo dõi đường huyết", "tracking_intro": "Ghi chép đều đặn giúp bạn nhận ra thay đổi.", "today_record": "Ghi hôm nay",
        "previous_month": "Tháng trước", "next_month": "Tháng sau", "year": "Năm", "month": "Tháng", "day": "ngày", "weekday": "Thứ",
        "in_range": "Trong mục tiêu", "above_range": "Cao hơn tham chiếu", "threshold": "Lúc đói ≤ 5.1 · Sau ăn 1 giờ ≤ 7.8 mmol/L",
        "date": "Ngày", "fasting": "Đường huyết lúc đói", "breakfast": "Bữa sáng", "lunch": "Bữa trưa", "dinner": "Bữa tối", "after_hour": "Sau ăn 1 giờ",
        "time": "Giờ", "food": "Món ăn", "notes": "Ghi chú", "entry": "Lần {number}", "no_data": "Chưa có dữ liệu, nhấn để nhập",
        "back_month": "Về bảng tháng", "daily_record": "Ghi chép hằng ngày", "form_intro": "Bạn có thể quay lại bổ sung dữ liệu vào từng thời điểm.",
        "morning_fasting": "Buổi sáng lúc đói", "fasting_help": "Đo sau khi thức dậy, trước khi ăn", "glucose": "Đường huyết", "meal_time": "Giờ bắt đầu ăn",
        "what_ate": "Đã ăn gì", "food_placeholder": "Món ăn, đồ uống hoặc khẩu phần", "after_meal_glucose": "Đường huyết sau ăn 1 giờ",
        "glucose_unit": "Đơn vị nhập", "glucose_unit_help": "Chọn đơn vị dùng để nhập; có thể khác với đơn vị hiển thị.", "display_glucose_unit": "Đơn vị hiển thị",
        "notes_placeholder": "Vận động, tình trạng cơ thể, thuốc hoặc ghi chú khác", "cancel": "Hủy", "save": "Lưu dữ liệu hôm nay",
        "time_period": "Thời điểm nhập", "morning": "Buổi sáng", "noon": "Buổi trưa", "evening": "Buổi tối", "period_hint": "Mục phù hợp với giờ hiện tại đã được mở. Bạn vẫn có thể chuyển sang mục khác.",
        "export_excel": "Tải Excel", "trend_title": "Xu hướng đường huyết tháng", "trend_intro": "Thay đổi hằng ngày theo bốn thời điểm đo", "no_chart_data": "Tháng này chưa có dữ liệu đường huyết",
        "error_title": "Trang này tạm thời không hiển thị", "back_home": "Về trang chủ", "login_error": "Tài khoản hoặc mật khẩu không đúng.",
        "setup_error": "Vui lòng nhập họ tên, tài khoản và mật khẩu ít nhất 8 ký tự.", "setup_success": "Đã tạo tài khoản. Vui lòng đăng nhập.",
        "saved": "Đã lưu dữ liệu.", "csrf_error": "Biểu mẫu đã hết hạn. Vui lòng tải lại trang.", "invalid_month": "Định dạng tháng không hợp lệ.",
        "invalid_glucose": "Đường huyết phải từ 1.0 đến 40.0: {value}", "field_too_long": "Nội dung quá dài: {field}", "unexpected": "Đã xảy ra lỗi không mong muốn.",
    },
    "en": {
        "tagline": "Your health data, clearly managed", "logout": "Log out", "disclaimer": "This tracker supports record keeping and does not replace medical advice",
        "welcome_back": "Welcome back", "login_title": "Sign in to your glucose journal", "login_intro": "Continue tracking your meals and glucose each day.",
        "username": "Username", "password": "Password", "login": "Sign in", "first_setup": "First-time setup", "setup_title": "Create the first user",
        "setup_intro": "Data is stored only in this website's database.", "display_name": "Name", "login_username": "Login username",
        "password_hint": "At least 8 characters", "create_account": "Create and get started", "monthly_overview": "Monthly health summary",
        "tracking_title": "Glucose tracking", "tracking_intro": "Consistent records make changes easier to see.", "today_record": "Today's record",
        "previous_month": "Previous month", "next_month": "Next month", "year": "Year", "month": "Month", "day": "day", "weekday": "Day",
        "in_range": "Within target", "above_range": "Above reference", "threshold": "Fasting ≤ 5.1 · One hour after meals ≤ 7.8 mmol/L",
        "date": "Date", "fasting": "Fasting glucose", "breakfast": "Breakfast", "lunch": "Lunch", "dinner": "Dinner", "after_hour": "1 hour after",
        "time": "Time", "food": "Meal", "notes": "Notes", "entry": "Entry {number}", "no_data": "No data yet — tap to enter",
        "back_month": "Back to month", "daily_record": "Daily record", "form_intro": "You can save now and return to complete each time period later.",
        "morning_fasting": "Morning fasting", "fasting_help": "Measure after waking and before eating", "glucose": "Glucose", "meal_time": "Meal start time",
        "what_ate": "What did you eat?", "food_placeholder": "Food, drink, or portion", "after_meal_glucose": "Glucose one hour after meal",
        "glucose_unit": "Input unit", "glucose_unit_help": "Choose the unit used for entry; it can differ from the display unit.", "display_glucose_unit": "Display unit",
        "notes_placeholder": "Exercise, symptoms, medication, or other notes", "cancel": "Cancel", "save": "Save today's record",
        "time_period": "Entry period", "morning": "Morning", "noon": "Midday", "evening": "Evening", "period_hint": "The suggested period is open based on the current time. You can switch periods at any time.",
        "export_excel": "Download Excel", "trend_title": "Monthly glucose trend", "trend_intro": "Daily changes across four measurement periods", "no_chart_data": "No glucose data for this month",
        "error_title": "This page is temporarily unavailable", "back_home": "Back to home", "login_error": "Incorrect username or password.",
        "setup_error": "Enter a name and username; password must be at least 8 characters.", "setup_success": "Account created. Please sign in.",
        "saved": "Record saved.", "csrf_error": "This form has expired. Refresh the page and try again.", "invalid_month": "Invalid month format.",
        "invalid_glucose": "Glucose must be between 1.0 and 40.0: {value}", "field_too_long": "Field is too long: {field}", "unexpected": "An unexpected error occurred.",
    },
}


def get_language():
    code = session.get("language", "zh")
    return code if code in LANGUAGES else "zh"


def translate(key, **kwargs):
    text = TRANSLATIONS[get_language()].get(key, TRANSLATIONS["zh"].get(key, key))
    return text.format(**kwargs) if kwargs else text
