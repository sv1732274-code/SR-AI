from flask import Flask, request, jsonify, render_template_string
from brain import reply

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="hi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#10182d">
<title>SR AI</title>
<link rel="manifest" href="/static/manifest.json">
<link rel="icon" href="/static/icon.svg">
<style>
*{box-sizing:border-box}
body{margin:0;background:#0b1120;color:#f4f7ff;font-family:Arial,sans-serif}
header{padding:17px;background:#121e38;border-bottom:1px solid #263958;
display:flex;align-items:center;gap:12px}
.logo{width:43px;height:43px;border-radius:14px;background:#168cff;
display:grid;place-items:center;font-size:21px;font-weight:bold}
h2{margin:0;color:#65c4ff}
small{color:#9aacc7}
#chat{height:calc(100dvh - 190px);overflow-y:auto;padding:15px}
.msg{padding:13px 15px;border-radius:16px;margin:12px 0;
max-width:90%;white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.55}
.you{background:#145ba5;margin-left:auto}
.ai{background:#1a2943;margin-right:auto;border:1px solid #2b4163}
#status{color:#8fa6c8;text-align:center;padding:5px;font-size:12px}
.bottom{position:sticky;bottom:0;background:#101a30;padding:12px;
border-top:1px solid #263958}
.controls{display:flex;gap:8px}
input{min-width:0;flex:1;padding:14px;border:1px solid #395173;
border-radius:13px;background:#172642;color:white;font-size:16px}
button{border:0;border-radius:12px;padding:12px 15px;
background:#168cff;color:white;font-weight:bold}
.tools{display:flex;justify-content:center;gap:10px;margin-top:9px}
.tools button{background:#253958}
button:active{opacity:.7}
</style>
</head>
<body>
<header>
<div class="logo">SR</div>
<div><h2>SR AI</h2><small>Your smart assistant</small></div>
</header>
<div id="chat"></div>
<div id="status">ऑनलाइन जानकारी खोजने के लिए तैयार</div>
<div class="bottom">
<div class="controls">
<input id="msg" placeholder="अपना सवाल पूछो..." autocomplete="off">
<button onclick="send()">भेजो</button>
</div>
<div class="tools">
<button onclick="listen()">🎙️ बोलो</button>
<button onclick="toggleVoice()" id="voice">🔊 Voice ON</button>
<button onclick="clearChat()">🗑️ साफ</button>
</div>
</div>
<script>
const chat=document.getElementById('chat');
const input=document.getElementById('msg');
const status=document.getElementById('status');
let history=JSON.parse(localStorage.getItem('sr_history')||'[]');
let voiceOn=true;

function add(who,text,save=true){
 let d=document.createElement('div');
 d.className='msg '+(who==='You'?'you':'ai');
 d.textContent=(who==='You'?'तुम: ':'SR AI: ')+text;
 chat.appendChild(d);
 chat.scrollTop=chat.scrollHeight;
 if(save){
  history.push({who,text});
  if(history.length>100)history=history.slice(-100);
  localStorage.setItem('sr_history',JSON.stringify(history));
 }
}
history.forEach(x=>add(x.who,x.text,false));
if(!history.length)add('SR AI','नमस्ते! मैं SR AI हूँ। मुझसे कुछ भी पूछो।');

async function send(){
 let q=input.value.trim();
 if(!q)return;
 input.value='';
 add('You',q);
 status.textContent='SR AI जानकारी खोज रहा है...';
 try{
  let r=await fetch('/chat',{
   method:'POST',
   headers:{'Content-Type':'application/json'},
   body:JSON.stringify({message:q})
  });
  let d=await r.json();
  add('SR AI',d.reply);
  status.textContent='जवाब तैयार है';
  if(voiceOn && 'speechSynthesis' in window){
   speechSynthesis.cancel();
   let u=new SpeechSynthesisUtterance(d.reply);
   u.lang=/[\\u0900-\\u097F]/.test(d.reply)?'hi-IN':'en-US';
   speechSynthesis.speak(u);
  }
 }catch(e){
  add('SR AI','सर्वर से कनेक्शन नहीं हो पाया।');
  status.textContent='कनेक्शन जाँचें';
 }
}

input.addEventListener('keydown',e=>{if(e.key==='Enter')send()});

function listen(){
 let R=window.SpeechRecognition||window.webkitSpeechRecognition;
 if(!R){alert('इस ब्राउज़र में Voice Recognition उपलब्ध नहीं है।');return;}
 let rec=new R();
 rec.lang='hi-IN';
 rec.onstart=()=>status.textContent='सुन रहा हूँ...';
 rec.onresult=e=>{
  input.value=e.results[0][0].transcript;
  send();
 };
 rec.onerror=()=>status.textContent='आवाज़ समझ नहीं आई। फिर कोशिश करो।';
 rec.start();
}

function toggleVoice(){
 voiceOn=!voiceOn;
 document.getElementById('voice').textContent=voiceOn?'🔊 Voice ON':'🔇 Voice OFF';
 if(!voiceOn)speechSynthesis.cancel();
}

function clearChat(){
 if(!confirm('क्या पूरी चैट मिटानी है?'))return;
 history=[];
 localStorage.removeItem('sr_history');
 chat.innerHTML='';
 add('SR AI','नमस्ते! मैं SR AI हूँ।');
}
</script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/chat", methods=["POST"])
def chat():
    q = (request.json or {}).get("message", "")
    return jsonify({"reply": reply(str(q))})

@app.route("/health")
def health():
    return jsonify({"status": "SR AI online"})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
