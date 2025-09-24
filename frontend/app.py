import json
import os
import requests
import streamlit as st

BACKEND = os.getenv('BACKEND_BASE_URL', 'http://localhost:8000')

st.set_page_config(page_title='Exam Practice Assistant', page_icon="🩺")
st.title('🩺 Exam Practice Assistant — Phase A')


if 'current_id' not in st.session_state:
    st.session_state.current_id = None
    st.session_state.question = None
    st.session_state.options = []

col1, _ = st.columns(2)
with col1:
    if st.button('Quiz Me'):
        r = requests.get(f'{BACKEND}/quiz/random', timeout=30)
        r.raise_for_status()
        q = r.json()
        st.session_state.current_id = q['id']
        st.session_state.question = q['question']
        st.session_state.options = q['options']

if st.session_state.current_id is not None:
    st.subheader('Current Question')
    st.write(st.session_state.question)

    answer_idx = st.radio(
        'Choose an option:',
        options=range(len(st.session_state.options)),
        format_func=lambda i: st.session_state.options[i],
        key='answer_radio'
    )

    if st.button('Submit Answer'):
        payload = {
            'id': st.session_state.current_id,
            'user_answer': int(answer_idx)
        }

        r = requests.post(f'{BACKEND}/quiz/answer', json=payload, timeout=30)
        r.raise_for_status()
        res = r.json()

        if res['correct']:
            st.success(res['message'])
        else:
            st.error(res['message'])

else:
    st.info('Click "Quiz me" to get your first question')
