import random
import streamlit as st

# Set up the mobile-friendly page
st.set_page_config(page_title="Month Number Game", page_icon="📅", layout="centered")

# Dictionary mapping month numbers to names
MONTHS = {
    1: "January",
    2: "February",
    3: "March",
    4: "April",
    5: "May",
    6: "June",
    7: "July",
    8: "August",
    9: "September",
    10: "October",
    11: "November",
    12: "December",
}

# Reverse lookup to easily find the number for a given month name
NAME_TO_NUM = {name: num for num, name in MONTHS.items()}
MODE_NAME_TO_NUMBER = "Month name → number"
MODE_NUMBER_TO_NAME = "Month number → name"

# Initialize game memory (session state)
if "kid_name" not in st.session_state:
  st.session_state.kid_name = ""
if "game_mode" not in st.session_state:
  st.session_state.game_mode = MODE_NAME_TO_NUMBER
if "month_order" not in st.session_state:
  st.session_state.month_order = random.sample(list(MONTHS.values()), k=len(MONTHS))
if "current_month_index" not in st.session_state:
  st.session_state.current_month_index = 0
if "score" not in st.session_state:
  st.session_state.score = 0
if "wrong_answer_count" not in st.session_state:
  st.session_state.wrong_answer_count = 0
if "wrong_attempts" not in st.session_state:
  st.session_state.wrong_attempts = {month: 0 for month in MONTHS.values()}
if "feedback" not in st.session_state:
  st.session_state.feedback = None
if "is_correct" not in st.session_state:
  st.session_state.is_correct = False
if "question_answered" not in st.session_state:
  st.session_state.question_answered = False

st.title("📅 Month Number Challenge!")

# --- SCREEN 1: Ask for the kid's name ---
if not st.session_state.kid_name:
  st.subheader("Welcome! Let's play a game.")
  name_input = st.text_input("What is your name?", placeholder="Type name here...")
  selected_mode = st.radio(
      "Choose how to play:",
      [MODE_NAME_TO_NUMBER, MODE_NUMBER_TO_NAME],
  )
  if st.button("Start Playing! 🚀", use_container_width=True):
    if name_input.strip():
      st.session_state.kid_name = name_input.strip().title()
      st.session_state.game_mode = selected_mode
      st.rerun()
    else:
      st.warning("Please enter your name first!")

# --- SCREEN 2: The Main Game ---
else:
  name = st.session_state.kid_name

  # Header with name and score
  col1, col2, col3 = st.columns([3, 1, 1])
  with col1:
    st.markdown(f"### Hi **{name}**! 👋")
  with col2:
    st.metric("Correct", st.session_state.score)
  with col3:
    st.metric("Wrong", st.session_state.wrong_answer_count)

  st.divider()

  if st.session_state.current_month_index == len(st.session_state.month_order):
    st.success(f"Challenge complete, {name}! You answered all 12 months.")
    st.subheader("Your results")
    st.table(
        [
            {
                "Month": month,
                "Question": (
                    month
                    if st.session_state.game_mode == MODE_NAME_TO_NUMBER
                    else NAME_TO_NUM[month]
                ),
                "Correct answer": (
                    NAME_TO_NUM[month]
                    if st.session_state.game_mode == MODE_NAME_TO_NUMBER
                    else month
                ),
                "Correct answers": (
                    1 if st.session_state.wrong_attempts[month] == 0 else 0
                ),
                "Wrong answers": st.session_state.wrong_attempts[month],
            }
            for month in st.session_state.month_order
        ]
    )
    if st.button("Play Again 🔄", type="primary", use_container_width=True):
      st.session_state.month_order = random.sample(
          list(MONTHS.values()), k=len(MONTHS)
      )
      st.session_state.current_month_index = 0
      st.session_state.score = 0
      st.session_state.wrong_answer_count = 0
      st.session_state.wrong_attempts = {month: 0 for month in MONTHS.values()}
      st.session_state.feedback = None
      st.session_state.is_correct = False
      st.session_state.question_answered = False
      st.session_state.kid_name = ""
      st.rerun()
  else:
    target = st.session_state.month_order[st.session_state.current_month_index]
    correct_num = NAME_TO_NUM[target]
    name_to_number = st.session_state.game_mode == MODE_NAME_TO_NUMBER
    st.caption(
        f"Month {st.session_state.current_month_index + 1} of "
        f"{len(st.session_state.month_order)}"
    )

    # Pose the question
    st.markdown(
        (
            f"<h2 style='text-align: center;'>What number month is "
            f"<span style='color: #FF4B4B;'>{target}</span>?</h2>"
            if name_to_number
            else f"<h2 style='text-align: center;'>Which month is number "
            f"<span style='color: #FF4B4B;'>{correct_num}</span>?</h2>"
        ),
        unsafe_allow_html=True,
    )
    st.write("")

    # Display feedback message if a button was clicked
    if st.session_state.feedback:
      if st.session_state.is_correct:
        st.success(st.session_state.feedback)
      else:
        st.error(st.session_state.feedback)

    # Move on after either a correct or incorrect answer.
    if st.session_state.question_answered:
      if st.button("Next Question ➡️", type="primary", use_container_width=True):
        st.session_state.current_month_index += 1
        st.session_state.feedback = None
        st.session_state.is_correct = False
        st.session_state.question_answered = False
        st.rerun()
    else:
      # Show a 3x4 grid of answers.
      for row in range(4):
        cols = st.columns(3)
        for col_idx in range(3):
          answer_index = row * 3 + col_idx
          if name_to_number:
            answer = answer_index + 1
            label = str(answer)
            button_key = f"number_{answer}"
            answer_is_correct = answer == correct_num
          else:
            answer = list(MONTHS.values())[answer_index]
            label = answer
            button_key = f"month_{answer}"
            answer_is_correct = answer == target

          if cols[col_idx].button(
              label, key=button_key, use_container_width=True
          ):
            st.session_state.question_answered = True
            if answer_is_correct:
              st.session_state.score += 1
              st.session_state.is_correct = True
              if name_to_number:
                st.session_state.feedback = (
                    f"🎉 Awesome job, {name}! You are correct! "
                    f"{target} is month #{correct_num}!"
                )
              else:
                st.session_state.feedback = (
                    f"🎉 Awesome job, {name}! You are correct! "
                    f"Month #{correct_num} is {target}!"
                )
              st.balloons()
            else:
              st.session_state.wrong_answer_count += 1
              st.session_state.wrong_attempts[target] += 1
              if name_to_number:
                st.session_state.feedback = (
                    f"❌ Not quite, {name}. The correct answer is "
                    f"**{correct_num}**. Move on to the next question."
                )
              else:
                st.session_state.feedback = (
                    f"❌ Not quite, {name}. The correct answer is "
                    f"**{target}**. Move on to the next question."
                )
            st.rerun()
