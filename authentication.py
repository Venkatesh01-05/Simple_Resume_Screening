import streamlit as st
from database import create_user,Authenticate_user

#decision making whether the session is on or off
def init_session_setup():
    if "logged_in" not in st.session_state:
        st.session_state.logged_in=False
    if "user" not in st.session_state:
        st.session_state.logged_in=None
#for logout
def logout():
    st.session_state.logged_in=False
    st.session_state.user=None
    st.rerun()
#login page
def login_page():
    st.title("Simple_Resume_screening")
    st.caption("Please Log in or Create Account to continue")
    login_tab,signup_tab=st.tabs(["Login","Sign Up"])
    with login_tab:
        with st.form("Login Form"):
            username=st.text_input("UserName")
            password=st.text_input("Password",type="password")
            submit=st.form_submit_button("Log In")
            if submit:
                if not username or not password:
                    st.warning("Please Enter both username and password")
                else:
                    user=Authenticate_user(username,password)
                    if user:
                        st.session_state.logged_in=True
                        st.session_state.user=user
                        st.success(f"Welcome back,{user}")
                        st.rerun()
                    else:
                        st.error("Invalid username or password")
    with signup_tab:
        with st.form("signup form"):
            new_username = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password", type="password")
            confirm_password = st.text_input("Confirm password", type="password")
            submitted=st.form_submit_button("Create Account")
            if submitted:
                if not new_username or not new_password:
                    st.warning("Please fill all fields")
                elif new_password!=confirm_password:
                    st.error("password doesn't match")
                elif len(new_password)<6:
                    st.warning("password must be atleast 6 characters")
                else:
                    success,message=create_user(new_username,new_password)
                    if success:
                        st.success(message+"u can login from login tab")
                    else:
                        st.error(message)