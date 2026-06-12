import streamlit as st
import os

st.set_page_config(page_title="قالب الأخبار التلقائي", layout="centered")
st.title("📺 صانع الفيديوهات الإخبارية التلقائي")
st.write("اكتب النص وارفع الفيديو ليتم توليد المقطع فوراً بنفس القالب الثابت.")

# مدخلات المستخدم في الواجهة
st.subheader("1. البيانات المطلوبة")
news_text = st.text_input("اكتب عنوان الخبر الرئيسي:", "احتجاجات بسبب الكهرباء في عدن")
broll_file = st.file_uploader("ارفع فيديو اللقطات الخارجية (الشارع):", type=["mp4", "mov", "avi"])

if st.button("🎬 توليد الفيديو الآن"):
    if not broll_file:
        st.error("الرجاء رفع فيديو اللقطات الخارجية أولاً!")
    else:
        st.success(f"🎉 واجهة البرنامج تعمل بنجاح! النص المستلم: '{news_text}'")
        st.info("ملاحظة: لدمج الفيديو الحقيقي، تأكد من رفع ملف المذيعة anchor.mp4 بجانب الكود.")
