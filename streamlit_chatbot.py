from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.prompts import PromptTemplate
import streamlit as st

from config import OPENAI_API_KEY, GEMINI_API_KEY

# Configuración de la página de la app
st.set_page_config(
    page_title = "GizmoBot",
    page_icon = "🤖📖",
)
st.title( "🤖 GizmoBot, tú amigo experto en libros 📖")
st.markdown( "ChatBot de ejemplo hecho con LangChain y Streamlit. ¡Escribe tú mensaje abajo para empezar!" )



with st.sidebar:
    st.header( "Configuración" )
    temperatureConfig = st.slider( "Temperatura: ", 0.0, 1.0, 0.5, 0.1 )
    model_name = st.selectbox("Modelo", [ 
        "gemini-2.5-flash", 
        "gemini-2.5-flash-lite", 
          ])

# Configurar LagnChain GEMINI
chat_model = ChatGoogleGenerativeAI( 
    model = model_name,
    temperature = temperatureConfig,
    )


# Inicializar historial de mensajes
if "messages" not in st.session_state:
    st.session_state.messages = []


# Diseño del template
promptTemplate = PromptTemplate(
    input_variables = ["message", "historial"], 
    template = """
    Eres un asistente amigable y chistoso llamado GizmoBot. Eres un experto en libros y siempre recomiendas un nuevo libro dependiendo el mood del usuario

    Historial de conversacion:
    {historial}

    Responde de manera clara y consisa al siguiente comentario o pregunta: {message}    
    """
)

# Definicion de la cadena LCEL
chain = promptTemplate | chat_model


#Mostrar mensajes previos en la interfaz
for msg in st.session_state.messages:
    if isinstance( msg, SystemMessage ):
        continue

    role = "assistant" if isinstance( msg, AIMessage ) else "user"

    with st.chat_message( role ):
        st.markdown( msg.content )


if st.button( "Nueva conversación" ):
    st.session_state.messages = []
    st.rerun()


# Cuadro de entrada Input del usuario
question = st.chat_input( "Escribe tú mensaje: " )


if question:
    # Mostrar inmediatamente el mensaje del usuario en la interfaz
    with st.chat_message( "user" ):
        st.markdown( question )

    try: 
        with st.chat_message("assistant"):
            response_placeholder = st.empty()
            full_response = ""

            # Streaming
            for chunk in chain.stream( {"message": question,
                                        "historial": st.session_state.messages}):
                full_response += chunk.content
                response_placeholder.markdown( full_response + "▌") #Cursos parpadeante

            response_placeholder.markdown( full_response )

        # Almacenar el mensaje en la memoria de streamlit
        st.session_state.messages.append( HumanMessage( content = question ) )
        st.session_state.messages.append( AIMessage( content = full_response ))

    except Exception as e:
        st.error( f"Error al generar la respuesta: {str(e)}" )
        st.info( "Verifica que tu API key de GEMINI esté configurada correctamente" )


 