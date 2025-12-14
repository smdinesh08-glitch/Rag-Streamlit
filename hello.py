import streamlit as st


#st.title("our first streamlit App")
#st.write("Hello world!")


# st.title("This is the title")
# st.header("This is header")
# st.subheader("This is subheader")
# st.text("This is plain text")
# st.write("write fundtion can display")
# st.markdown("**Bold text---Italic text****")


# Taking input from user
# name= st.text_input("What is your name:")
# st.write(f"Hello,{name}")

#Number input

# age=st.number_input("How old are you?",min_value=1,max_value=100)
# st.write(f"you are {age} years old ")

#slider
# temperature=st.slider("Select temerature ",0,100,25)
# st.write(f"temperature : {temperature}C")

#Button
# if st.button("CLick me"):
#     st.write("Button was clicked")
#     st.ballons()

# select Box (Drop down)
# option=st.selctbox(
#     "choose your favourite fruit:"
#     ["Apple","Bannan","Orange"]
# )
# st.write(f"you selected :{option}")


#Layout Componenet
# col1,col2=st.columns(2)

# with col1:
#     st.header("Left side")
#     st.write("This is on the left")

# with col2:
#     st.header("Right side")
#     st.write("This is on the Right")


# sidebar
# st.sidebar.title("settings")
# option=st.sidebar.selectbox("choose",["Account Settings","AI Assitance"])


# To Upload the file

# uploaded_file=st.file_uploader("Choose a file")

# if uploaded_file is not None:
#     st.write("File Uploaded succesfully")
#     st.write(f"Filename:" ,{uploaded_file})


