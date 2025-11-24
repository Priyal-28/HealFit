#!/usr/bin/env python3
import streamlit as st
from planner import generate_30_day_plan

st.set_page_config(page_title='healfit', page_icon=':heart:', layout='wide')

st.markdown("""
<style>
body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial; }
.metric { background: #f8fafc; padding: 12px; border-radius: 8px; }
</style>
""", unsafe_allow_html=True)

col1, col2 = st.columns([3, 1])
with col1:
    st.title('healfit')
    st.markdown('A simple demo Diet & Workout planner — enter your details to generate a 30-day routine.')
with col2:
    if st.button('Load demo (70kg, 1.75m, 30y, male, moderate)'):
        st.session_state['weight'] = 70.0
        st.session_state['height'] = 1.75
        st.session_state['age'] = 30
        st.session_state['sex'] = 'male'
        st.session_state['activity'] = 'moderate'
        st.session_state['goal'] = 'maintain'
        st.session_state['intensity'] = 'moderate'

# Sidebar inputs
with st.sidebar.form('user_input'):
    st.sidebar.header('Your details')
    weight = st.number_input('Weight (kg)', min_value=20.0, max_value=300.0, value=st.session_state.get('weight', 70.0))
    height = st.number_input('Height (m)', min_value=0.5, max_value=2.5, value=st.session_state.get('height', 1.75))
    age = st.number_input('Age', min_value=10, max_value=120, value=st.session_state.get('age', 30), step=1)
    sex = st.selectbox('Sex', options=['male', 'female'], index=0)
    activity = st.selectbox('Activity level', options=['low', 'moderate', 'high'], index=1)
    goal = st.selectbox('Goal', options=['lose', 'maintain', 'gain'], index=1)
    intensity = st.selectbox('Plan intensity', options=['low', 'moderate', 'high'], index=1)
    profession = st.text_input('Profession (optional)', value=st.session_state.get('profession', ''))
    wake_time = st.text_input('Wake time (HH:MM)', value=st.session_state.get('wake_time', '06:30'))
    work_end_time = st.text_input('Work end time (HH:MM)', value=st.session_state.get('work_end_time', '18:00'))
    steps_goal = st.number_input('Daily steps goal', min_value=0, max_value=50000, value=st.session_state.get('steps_goal', 8000), step=500)
    submitted = st.form_submit_button('Generate 30-day plan')

if submitted or all(k in st.session_state for k in ['weight','height','age','sex','activity']):
    w = st.session_state.get('weight', weight)
    h = st.session_state.get('height', height)
    a = st.session_state.get('age', age)
    s = st.session_state.get('sex', sex)
    act = st.session_state.get('activity', activity)
    goal = st.session_state.get('goal', goal)
    intensity = st.session_state.get('intensity', intensity)

    plan = generate_30_day_plan(
        float(w), float(h), int(a), s, act,
        goal=goal, intensity=intensity,
        profession=profession, wake_time=wake_time, work_end_time=work_end_time, steps_goal=int(steps_goal)
    )

    # Display summary metrics
    summary = plan.get('Summary', [])
    bmr = next((x for x in summary if x.startswith('BMR:')), 'BMR: N/A')
    tdee = next((x for x in summary if x.startswith('TDEE:')), 'TDEE: N/A')
    cal_target = next((x for x in summary if x.startswith('Calorie target:')), 'Calorie target: N/A')

    mcol1, mcol2, mcol3 = st.columns(3)
    mcol1.markdown(f"<div class='metric'><strong>{bmr.split(':',1)[1].strip()}</strong><br><small>BMR</small></div>", unsafe_allow_html=True)
    mcol2.markdown(f"<div class='metric'><strong>{tdee.split(':',1)[1].strip()}</strong><br><small>TDEE</small></div>", unsafe_allow_html=True)
    mcol3.markdown(f"<div class='metric'><strong>{cal_target.split(':',1)[1].strip()}</strong><br><small>Target</small></div>", unsafe_allow_html=True)

    st.markdown('---')

    # Day selector + download
    day_options = [k for k in plan.keys() if k.startswith('Day ')]
    selected_day = st.selectbox('Show day', options=day_options, index=0)

    st.subheader(selected_day)
    for item in plan[selected_day]:
        st.write('- ' + item)

    # CSV download for full plan
    import csv, io
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(['Day','Item'])
    for day in day_options:
        for it in plan[day]:
            writer.writerow([day, it])
    st.download_button('Download full plan (CSV)', data=buf.getvalue(), file_name='healfit_plan.csv', mime='text/csv')

    st.markdown('---')
    st.write('This is a demo planner and not a substitute for professional advice.')
