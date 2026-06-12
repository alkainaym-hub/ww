import streamlit as st
from moviepy.editor import VideoFileClip, CompositeVideoClip, ImageClip
from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display
import os

st.set_page_config(page_title="صانع الفيديوهات الإخبارية الاحترافي", layout="centered")
st.title("📺 قالب الأخبار التلقائي المتكامل")
st.write("اكتب النص، ارفع فيديو الشارع، ثم قم بتحميل المقطع النهائي مباشرة.")

# 1. مدخلات المستخدم في الواجهة
news_title = st.text_input("اكتب عنوان الخبر الرئيسي (السطر الأول):", "محاولات لاستغلال أزمة الكهرباء")
news_subtitle = st.text_input("اكتب تفاصيل الخبر (السطر الثاني):", "مطالبات شعبية بوضع حلول عاجلة في عدن")
broll_file = st.file_uploader("ارفع فيديو اللقطات الخارجية (الشارع):", type=["mp4", "mov"])

# دالة برمجية لإصلاح وتشكيل النصوص العربية ليتم قراءتها بشكل صحيح من اليمين لليسار
def process_arabic_text(text):
    reshaped_text = arabic_reshaper.reshape(text)
    bidi_text = get_display(reshaped_text)
    return bidi_text

# دالة برمجية لصنع شريط الأخبار الملون (أحمر وأبيض) كصورة مدمجة
def create_news_bar_image(title, subtitle, width=1080, height=250):
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # رسم المستطيل الأحمر والأبيض الخاص بالشريط الإخباري
    draw.rectangle([(50, 20), (1030, 120)], fill=(204, 0, 0, 255)) 
    draw.rectangle([(50, 120), (1030, 220)], fill=(255, 255, 255, 255)) 
    
    try:
        font_title = ImageFont.truetype("arial.ttf", 45)
        font_sub = ImageFont.truetype("arial.ttf", 35)
    except:
        font_title = ImageFont.load_default()
        font_sub = ImageFont.load_default()
        
    draw.text((990, 40), process_arabic_text(title), fill=(255, 255, 255), font=font_title, anchor="rm")
    draw.text((990, 145), process_arabic_text(subtitle), fill=(0, 0, 0), font=font_sub, anchor="rm")
    
    img.save("news_bar.png")
    return "news_bar.png"

# 2. بدء المعالجة وإنشاء أزرار التحميل
if st.button("🎬 توليد وتصدير الفيديو النهائي"):
    if not broll_file:
        st.error("الرجاء رفع فيديو اللقطات الخارجية (الشارع) أولاً!")
    elif not os.path.exists("anchor.mp4"):
        st.error("خطأ: يرجى وضع فيديو المذيعة الثابت في نفس مجلد الكود وتسميته 'anchor.mp4'")
    else:
        with st.spinner("⏳ جاري المونتاج التلقائي ودمج المقاطع... انتظر قليلاً"):
            try:
                # أ) حفظ فيديو الشارع المرفوع مؤقتاً لقراءته بواسطة MoviePy
                with open("temp_broll.mp4", "wb") as f:
                    f.write(broll_file.getbuffer())
                
                # ب) تحميل مقاطع الفيديو (المذيعة والشارع)
                anchor_clip = VideoFileClip("anchor.mp4")
                broll_clip = VideoFileClip("temp_broll.mp4")
                
                # توحيد المقاسات لتناسب الريلز (1080x1920)
                anchor_clip = anchor_clip.resize((1080, 1920))
                broll_clip = broll_clip.resize((1080, 1920))
                
                # ج) دمج الفيديوهات تتابعياً (فيديو المذيعة أولاً ثم فيديو الشارع)
                # تم ضبط وقت فيديو الشارع ليناسب طول الملف المرفوع تلقائياً
                duration_anchor = anchor_clip.duration
                broll_clip = broll_clip.set_start(duration_anchor)
                
                total_duration = duration_anchor + broll_clip.duration
                
                # د) توليد شريط الأخبار ودمجه كطبقة فوق الفيديو (Overlay)
                bar_img_path = create_news_bar_image(news_title, news_subtitle)
                
                # جعل شريط الأخبار يظهر على طول الفيديو كاملاً ويتم وضعه أسفل الشاشة
                news_bar_clip = (ImageClip(bar_img_path)
                                 .set_duration(total_duration)
                                 .set_position(("center", 1500))) # مكان الشريط أسفل الفيديو
                
                # هـ) تجميع الفيديو النهائي
                final_video = CompositeVideoClip([anchor_clip, broll_clip, news_bar_clip], size=(1080, 1920))
                final_video.duration = total_duration
                
                # و) تصدير الفيديو وحفظه كملف نهائي
                output_path = "final_news_reels.mp4"
                final_video.write_videofile(output_path, fps=24, codec="libx264", audio_codec="aac")
                
                # إغلاق المقاطع لتحرير الذاكرة
                anchor_clip.close()
                broll_clip.close()
                final_video.close()
                
                # ز) عرض الفيديو في الواجهة وتوفير زر التحميل للمستخدم
                st.success("🎉 تم تجهيز الفيديو بنجاح!")
                st.video(output_path)
                
                with open(output_path, "rb") as file:
                    st.download_button(
                        label="📥 تحميل الفيديو النهائي الآن",
                        data=file,
                        file_name="news_reels_final.mp4",
                        mime="video/mp4"
                    )
                    
                # ح) تنظيف الملفات المؤقتة من السيرفر بعد الانتهاء
                if os.path.exists("temp_broll.mp4"):
                    os.remove("temp_broll.mp4")
                    
            except Exception as e:
                st.error(f"حدث خطأ أثناء معالجة الفيديو: {e}")
