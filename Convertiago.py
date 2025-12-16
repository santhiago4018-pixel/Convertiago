import streamlit as st
from PIL import Image
import io

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(page_title="Convertiago", page_icon="🔄", layout="centered")

st.title("🔄 Convertiago")
st.markdown("Sube tu archivo, elige el formato y descarga. Ahora soporta PDF.")

# --- LÓGICA DE CONVERSIÓN ---
# --- LÓGICA DE CONVERSIÓN ---
def convert_image(image_file, output_format, quality=85):
    """
    Toma un archivo de imagen y lo devuelve convertido en bytes.
    Soporta compresión vía el parámetro quality (solo para JPEG/PDF).
    """
    image = Image.open(image_file)
    
    # IMPORTANTE: PDF y JPEG no soportan transparencia (canales Alpha).
    if output_format.upper() in ["JPEG", "PDF"] and image.mode in ("RGBA", "P"):
        image = image.convert("RGB")
        
    buf = io.BytesIO()
    # "optimize=True" ayuda a reducir el tamaño también
    try:
        if output_format.upper() in ["JPEG", "PDF"]:
            image.save(buf, format=output_format, quality=quality, optimize=True)
        else:
            image.save(buf, format=output_format)
    except Exception:
        # Fallback por si algun formato no soporta quality (ej. PNG no usa quality parameter igual)
        image.save(buf, format=output_format)
        
    buf.seek(0)
    return buf

def convert_images_to_pdf(image_files, quality=85):
    """
    Toma una lista de archivos de imagen y genera un único PDF.
    """
    if not image_files:
        return None
        
    images = []
    first_image = None

    for img_file in image_files:
        img = Image.open(img_file)
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        images.append(img)

    if images:
        first_image = images[0]
        other_images = images[1:]
        
        buf = io.BytesIO()
        first_image.save(
            buf, 
            format="PDF", 
            save_all=True, 
            append_images=other_images, 
            quality=quality, 
            optimize=True
        )
        buf.seek(0)
        return buf
    return None

# --- INTERFAZ DE USUARIO ---

# 1. Área de subida
# 1. Área de subida
# AGREGADO: accept_multiple_files=True
uploaded_files = st.file_uploader("Sube tu imagen (o imágenes para PDF)", type=["png", "jpg", "jpeg", "webp", "bmp"], accept_multiple_files=True)

if uploaded_files:
    # Si subió 1 solo archivo, lo tratamos como lista de 1 para simplificar, 
    # pero mantenemos la lógica individual si el usuario no quiere mezclar.
    # LOGICA:
    # - Si > 1 archivo: Forzamos (o sugerimos) PDF Unificado.
    # - Si 1 archivo: Comportamiento normal.
    
    is_multiple = len(uploaded_files) > 1
    
    if is_multiple:
        st.info(f"Has subido {len(uploaded_files)} imágenes. Se activará el modo 'Unir a PDF'.")
    else:
        # Mostrar vista previa de la única imagen
        file_details = {"Nombre": uploaded_files[0].name, "Tipo": uploaded_files[0].type, "Tamaño": f"{uploaded_files[0].size / 1024:.2f} KB"}
        st.write(file_details)
        st.image(uploaded_files[0], caption="Imagen Original", width=300)

    st.markdown("---")

    # 2. Selector de opciones
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Configuración")
        
        if is_multiple:
            # Si son varios, solo PDF tiene sentido para unirlos (o ZIP, pero el req es PDF)
            format_option = "PDF"
            st.markdown("**Formato de salida:** PDF (Múltiples imágenes)")
        else:
            format_option = st.selectbox("Selecciona el formato", ["PNG", "JPEG", "PDF", "WEBP", "BMP", "ICO"])
            
        # AGREGADO: Slider de Compresión
        # Solo relevante para JPEG o PDF
        if format_option in ["JPEG", "PDF"]:
            quality = st.slider("Calidad / Compresión (Mayor es mejor calidad)", min_value=10, max_value=100, value=85)
        else:
            quality = 85 # Valor dummy

    with col2:
        st.subheader("Acción")
        convert_btn = st.button("🚀 Convertir Ahora")

    # 3. Procesamiento y Descarga
    if convert_btn:
        try:
            with st.spinner('Procesando...'):
                if is_multiple:
                    # Modo Fusión PDF
                    converted_file = convert_images_to_pdf(uploaded_files, quality=quality)
                    ext = "pdf"
                    mime_type = "application/pdf"
                    new_name = "imagenes_unidas.pdf"
                    
                    st.success("¡Imágenes unidas en PDF exitosamente!")
                else:
                    # Modo Individual
                    original_file = uploaded_files[0]
                    converted_file = convert_image(original_file, format_option, quality=quality)
                    
                    st.success(f"¡Convertido a {format_option} exitosamente!")
                    
                    ext = format_option.lower()
                    if format_option == "PDF":
                        mime_type = "application/pdf"
                    else:
                        mime_type = f"image/{ext}"
                    
                    new_name = original_file.name.split(".")[0] + f".{ext}"

                # 4. Botón de descarga
                st.download_button(
                    label=f"📥 Descargar Resultado",
                    data=converted_file,
                    file_name=new_name,
                    mime=mime_type
                )
        except Exception as e:
            st.error(f"Ocurrió un error: {e}")

# --- PIE DE PÁGINA ---
st.markdown("---")
st.caption("Hecho con Python y Streamlit")