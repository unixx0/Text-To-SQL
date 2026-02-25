import streamlit as st
from main import workflow, HumanMessage, config, Command

st.set_page_config(
    page_title= "Text-to-SQL"
)

st.title("Text-TO-SQL")

if "messages" not in st.session_state:
    st.session_state.messages = []

if "step" not in st.session_state:
    st.session_state.step= "query"


user_input= st.chat_input(placeholder= "Enter the query" if st.session_state.step== "query" else "Enter your decision in EITHER yes or no")

if user_input:
    st.session_state.messages.append(
        {"role": "user",
         "content": user_input}
    )   


    if st.session_state.step== "query":
        result= workflow.invoke(input= {
        "messages": HumanMessage(content= user_input)
        }, config= config)

        if result.get("__interrupt__"):
            st.session_state.step= "decision"
            st.session_state.messages.append(
            {"role": "assistant",
            "content": result["__interrupt__"][0].value}
            ) 

        else:
          st.session_state.messages.append(
        {"role": "assistant",
         "content": result["formatted_output"]}) 


    else:
        result= workflow.invoke(Command(resume= user_input), config= config)
        st.session_state.messages.append(
        {"role": "assistant",
         "content": result["formatted_output"]}) 
        
        st.session_state.step= "query"

for message in st.session_state.messages:
    with st.chat_message(message['role']):
        st.markdown(message['content'])

