import streamlit as st
import requests
import os
import urllib.parse

# 🔧 CONFIGURACIÓN
st.set_page_config(page_title="Mi Tienda", page_icon="️", layout="wide")

#  WHATSAPP (¡CAMBIA ESTO POR TU NÚMERO!)
WHATSAPP_NUMBER = "5215512345678"  # Ejemplo: 521 + 10 dígitos (México)

# 🔑 API KEY
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY") or st.secrets.get("OPENROUTER_API_KEY", "")
if not OPENROUTER_API_KEY:
    OPENROUTER_API_KEY = st.sidebar.text_input(" OpenRouter API Key", type="password")

# 📦 ESTADO
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "selected_product" not in st.session_state:
    st.session_state.selected_product = None
if "show_chat" not in st.session_state:
    st.session_state.show_chat = False

# 📦 CATÁLOGO DE PRODUCTOS
PRODUCTOS = [
    {"name": "Premium", "price": 25.00, "desc": "Calidad garantizada.", "img": "images/accesorios1.jpg"},
    {"name": "Estilo", "price": 30.50, "desc": "Ideal para regalar.", "img": "images/accesorios2.jpg"},
    {"name": "Trendy", "price": 18.99, "desc": "Edición limitada.", "img": "images/accesorios3.jpg"},
    {"name": "Exclusive", "price": 45.00, "desc": "Acabados especiales.", "img": "images/accesorios4.jpg"},
]

def cargar_imagen(ruta):
    return ruta if os.path.exists(ruta) else "https://placehold.co/300x200/777/fff?text=Sin+Imagen"

def get_whatsapp_link(producto):
    msg = f"Hola, me interesa comprar: *{producto['name']}* (${producto['price']}). ¿Tienes disponibilidad?"
    return f"https://wa.me/{WHATSAPP_NUMBER}?text={urllib.parse.quote(msg)}"

#  PROMPT DEL SISTEMA
PRODUCT_LIST_STR = "\n".join([f"- {p['name']}: ${p['price']} | {p['desc']}" for p in PRODUCTOS])

def get_system_prompt(producto_seleccionado=None):
    base_prompt = f"""Eres el asistente oficial de esta tienda. Tu tono es cercano y profesional.
Conoces perfectamente estos productos:
{PRODUCT_LIST_STR}
Reglas:
1. Responde en español.
2. Enfócate en el producto que el usuario pregunte."""
    
    if producto_seleccionado:
        base_prompt += f"\n⚠️ El usuario pregunta sobre: **{producto_seleccionado['name']}** (${producto_seleccionado['price']})."
    return base_prompt

# 🌐 FUNCIÓN OPENROUTER
def call_openrouter(messages, model="openrouter/free"):
    if not OPENROUTER_API_KEY:
        return "⚠️ Configura tu API Key para usar el chat."
    
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://mi-tienda.streamlit.app",
        "X-Title": "Tienda Accesorios"
    }
    
    try:
        res = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json={"model": model, "messages": messages},
            timeout=30
        )
        res.raise_for_status()
        return res.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return f"❌ Error: {str(e)}"

# 🎨 INTERFAZ

st.markdown("""
<style>
    /* Botones dorados con hover effect */
    .stButton > button {
        background: linear-gradient(135deg, #C9A96E 0%, #D4B978 100%);
        color: #121212;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 10px 20px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 6px rgba(201, 169, 110, 0.2);
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(201, 169, 110, 0.4);
    }
    
    /* Tarjetas de producto con borde dorado sutil */
    [data-testid="stImage"] {
        border-radius: 12px;
        border: 1px solid rgba(201, 169, 110, 0.3);
        padding: 8px;
        background: #1C1C1C;
    }
    
    /* Precio destacado */
    .stSuccess {
        background: linear-gradient(135deg, rgba(201, 169, 110, 0.2), rgba(201, 169, 110, 0.1));
        border: 1px solid #C9A96E;
        border-radius: 8px;
        padding: 10px;
        text-align: center;
    }
    
    /* Chat con estilo elegante */
    [data-testid="stChatMessage"] {
        background: #1C1C1C;
        border-radius: 12px;
        border-left: 3px solid #C9A96E;
        margin: 8px 0;
    }
    
    /* Sidebar con fondo más oscuro */
    [data-testid="stSidebar"] {
        background: #0F0F0F;
        border-right: 1px solid rgba(201, 169, 110, 0.2);
    }
    
    /* Títulos con efecto dorado */
    h1, h2, h3 {
        background: linear-gradient(135deg, #C9A96E, #F4E5C2);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    /* Input de chat personalizado */
    [data-testid="stChatInput"] {
        border: 1px solid #C9A96E;
        border-radius: 20px;
        padding: 15px;
    }
    
    /* Animación de carga elegante */
    [data-testid="stSpinner"] {
        color: #C9A96E !important;
    }
</style>
""", unsafe_allow_html=True)

# Al inicio de la app, después del título
st.markdown("""
<div style='text-align: center; padding: 20px; margin-bottom: 30px;'>
    <h2 style='font-size: 28px; margin: 0;'>✨ Pequeños detalles, para el amor más grande ✨</h2>
    <p style='color: #C9A96E; font-style: italic;'>Regalos únicos para el Día de las Madres</p>
</div>
""", unsafe_allow_html=True)

# Cuadrícula
cols = st.columns(4)
for i, p in enumerate(PRODUCTOS):
    with cols[i]:
        st.image(cargar_imagen(p["img"]), use_container_width=True)
        st.subheader(p["name"])
        st.write(p["desc"])
        st.success(f"💰 **${p['price']}**")
        
        # Botones por producto
        col_ask, col_buy = st.columns(2)
        
        with col_ask:
            if st.button(" Preguntar", key=f"ask_{i}", use_container_width=True):
                st.session_state.selected_product = p
                st.session_state.show_chat = True
                st.session_state.chat_history = [] 
                st.rerun()
        
        with col_buy:
            whatsapp_url = get_whatsapp_link(p)
            # ✅ CORRECCIÓN AQUÍ: link_button NO lleva argumento 'key'
            st.link_button("🛒 Comprar", whatsapp_url, use_container_width=True)

# 💬 CHAT
if st.session_state.show_chat and st.session_state.selected_product:
    st.divider()
    col_prod, col_close = st.columns([4, 1])
    with col_prod:
        st.subheader(f"💬 Sobre: {st.session_state.selected_product['name']}")
    with col_close:
        if st.button("✖️ Cerrar", key="close_chat"):
            st.session_state.show_chat = False
            st.session_state.selected_product = None
            st.rerun()
    
    chat_container = st.container(height=250, border=True)
    with chat_container:
        if not st.session_state.chat_history:
            st.info(f"👋 Pregúntame sobre **{st.session_state.selected_product['name']}**.")
        
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    if prompt := st.chat_input(f"Pregunta sobre {st.session_state.selected_product['name']}..."):
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        with chat_container:
            with st.chat_message("user"):
                st.markdown(prompt)
        with chat_container:
            with st.chat_message("assistant"):
                with st.spinner("🤖 Respondiendo..."):
                    sys_prompt = get_system_prompt(st.session_state.selected_product)
                    msgs = [{"role": "system", "content": sys_prompt}] + st.session_state.chat_history
                    reply = call_openrouter(msgs)
                    st.markdown(reply)
                    st.session_state.chat_history.append({"role": "assistant", "content": reply})