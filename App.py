import streamlit as st
import sqlite3
import bcrypt
import pandas as pd

st.set_page_config(page_title="Secure User Management", layout="wide")

# CSS 
st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(rgba(0, 0, 0, 0.75), rgba(0, 0, 0, 0.75)), 
                    url('https://images.unsplash.com/photo-1550751827-4bd374c3f58b?q=80&w=2070') !important;
        background-size: cover !important;
        background-position: center !important;
        background-attachment: fixed !important;
    }
    /* تنسيق العناوين الخارجية (فوق المربع) */
    .outer-title { color: #F5F5DC !important; text-align: center !important; font-size: 2.8rem !important; font-weight: 800 !important; margin-top: 50px; margin-bottom: 2px; }
    .outer-framework { color: #A0AEC0 !important; text-align: center !important; font-size: 1.2rem !important; font-weight: 400 !important; margin-bottom: 30px; }
    
    /* تنسيق النصوص الداخلية (داخل المربع) */
    .sub-title { color: #E0E0E0 !important; text-align: center !important; font-size: 1.2rem !important; font-weight: 400 !important; margin-bottom: 25px; }
    .footer-text { color: #3B82F6 !important; text-align: center !important; font-size: 1.1rem !important; font-weight: bold !important; letter-spacing: 2px; margin-top: 25px; margin-bottom: 5px; text-align: center !important; }
    
    /* تصميم المربع الزجاجي */
    div[data-testid="stForm"] { background: rgba(255, 255, 255, 0.05) !important; backdrop-filter: blur(15px) !important; border-radius: 20px !important; border: 1px solid rgba(255, 255, 255, 0.2) !important; padding: 40px !important; }
    label p { color: white !important; font-weight: bold !important; }
    .stButton>button { background: linear-gradient(90deg, #3B82F6, #2563EB) !important; color: white !important; border-radius: 50px !important; width: 100% !important; }
    </style>
    """, unsafe_allow_html=True)


def init_db():
    conn = sqlite3.connect('users_secure.db')
    c = conn.cursor()
    c.execute('CREATE TABLE IF NOT EXISTS users (username TEXT PRIMARY KEY, password TEXT, role TEXT)')
    conn.commit()
    conn.close()

def hash_pw(password): 
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

def check_pw(password, hashed): 
    return bcrypt.checkpw(password.encode('utf-8'), hashed)


init_db()

# (Session State)
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user = None

#واجهة الدخول 
if not st.session_state.logged_in:
    
    st.markdown("<h1 class='outer-title'>Secure User Management System</h1>", unsafe_allow_html=True)
    st.markdown("<p class='outer-framework'>Advanced Security Framework for Data Protection</p>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1.4, 1])
    
    with col2:
        tab1, tab2 = st.tabs(["🔑 Login", "📝 Sign Up"])
        
        
        with tab1:
            with st.form("login"):
                st.markdown("<p class='sub-title'>🔒 Welcome Back! Please enter your details to sign in</p>", unsafe_allow_html=True)
                
                u = st.text_input("Username")
                p = st.text_input("Password", type="password")
                
                if st.form_submit_button("SIGN IN"):
                    conn = sqlite3.connect('users_secure.db')
                    c = conn.cursor()
                    c.execute("SELECT password FROM users WHERE username=?", (u,))
                    res = c.fetchone()
                    conn.close()
                    
                    if res and check_pw(p, res[0]):
                        st.session_state.logged_in = True
                        st.session_state.user = u
                        st.rerun()
                    else: 
                        st.error("خطأ في البيانات")
                
                
                st.markdown("<p class='footer-text'>YOUR SECURITY MATTERS</p>", unsafe_allow_html=True)
                        
        # إنشاء حساب جديد
        with tab2:
            with st.form("signup"):
                st.markdown("<p class='sub-title'>📝 Create Account - Register a new secure profile</p>", unsafe_allow_html=True)
                
                nu = st.text_input("New Username")
                np = st.text_input("New Password", type="password")
                if st.form_submit_button("CREATE"):
                    conn = sqlite3.connect('users_secure.db')
                    c = conn.cursor()
                    role = "Admin" if nu.lower() == "admin" else "User"
                    try:
                        c.execute("INSERT INTO users VALUES (?, ?, ?)", (nu, hash_pw(np), role))
                        conn.commit()
                        st.success("تم إنشاء الحساب بنجاح!")
                    except: 
                        st.error("الاسم موجود مسبقاً")
                    conn.close()
                
                st.markdown("<p class='footer-text'>YOUR SECURITY MATTERS</p>", unsafe_allow_html=True)

# (Dashboard) 
else:
    st.sidebar.title(f"Welcome {st.session_state.user}")
    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.rerun()

    # (Role-Based Access Control)
    if st.session_state.user.lower() == "admin":
        st.markdown("<h2 style='color:white;'>🛠 Admin Control Panel</h2>", unsafe_allow_html=True)
        st.info("لديك كامل الصلاحيات لإدارة النظام.")
        
        st.subheader("System Users List")
        conn = sqlite3.connect('users_secure.db')
        df = pd.read_sql_query("SELECT username, role FROM users", conn)
        st.dataframe(df, use_container_width=True)
        
        user_to_delete = st.selectbox("Select user to remove:", df['username'])
        if st.button("Delete Selected User"):
            if user_to_delete == "admin":
                st.warning("لا يمكنك حذف حساب المدير الرئيسي!")
            else:
                c = conn.cursor()
                c.execute("DELETE FROM users WHERE username=?", (user_to_delete,))
                conn.commit()
                st.success(f"تم حذف {user_to_delete} بنجاح.")
                st.rerun()
        conn.close()
        
    else:
        st.markdown("<h2 style='color:white;'>👤 User Dashboard</h2>", unsafe_allow_html=True)
        st.success("أهلاً بك. أنت الآن تتصفح النظام كمستخدم عادي.")
        