import os
from flask import Flask, render_template, request, send_file, jsonify
import yt_dlp

app = Flask(__name__)

# مجلد مؤقت لحفظ الأغاني لحظياً قبل إرسالها للزائر
TEMP_FOLDER = os.path.join(os.getcwd(), 'temp_songs')
if not os.path.exists(TEMP_FOLDER):
    os.makedirs(TEMP_FOLDER)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/download', methods=['POST'])
def download():
    data = request.get_json()
    url = data.get('url')
    
    if not url:
        return jsonify({'status': 'error', 'message': 'الرجاء وضع الرابط أولاً!'})

    # إعدادات قوية جداً لمنع قطع الاتصال (Timeout) وإجبار yt_dlp على التحميل بسلام
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(TEMP_FOLDER, '%(title)s.%(ext)s'),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'ffmpeg_location': r"C:\Users\muaml\Downloads\ffmpeg-8.1.2-full_build\ffmpeg-8.1.2-full_build\bin",
        
        # أسرار منع الـ Timeout وقطع الاتصال مع يوتيوب:
        'socket_timeout': 60,       # زيادة وقت الانتظار إلى 60 ثانية بدل ما يقطع بسرعة
        'retries': 10,              # إعادة المحاولة 10 مرات إذا صار قطع بالشبكة
        'fragment_retries': 10,
        'nocheckcertificate': True,
        'ignoreerrors': False,
        'quiet': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)
            base_name = os.path.splitext(filename)[0]
            mp3_filename = base_name + '.mp3'
            
        # إرسال اسم الملف للمتصفح حتى يبدأ يتحمل فوق
        file_basename = os.path.basename(mp3_filename)
        return jsonify({
            'status': 'success', 
            'download_url': f'/get_file/{file_basename}',
            'message': 'تم تجهيز الأغنية بنجاح!'
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': f'خطأ أثناء التحميل أو ضعف بالنت: {str(e)}'})

@app.route('/get_file/<filename>')
def get_file(filename):
    file_path = os.path.join(TEMP_FOLDER, filename)
    try:
        return send_file(file_path, as_attachment=True)
    except Exception as e:
        return "الملف غير موجود أو انتهت صلاحيته", 404

if __name__ == '__main__':
    app.run(debug=True, port=5000)