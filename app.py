import math
import random
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="減脂晚餐幸運轉盤", page_icon="🍽️", layout="wide")

# 36 道減脂料理
RECIPES = [
    "香煎雞胸肉佐時蔬",
    "檸檬蒜香雞腿排沙拉",
    "舒肥雞胸肉藜麥碗",
    "韓式泡菜雞胸拌飯",
    "味噌烤鯖魚佐青花菜",
    "香烤鮭魚佐蘆筍",
    "蒜香蝦仁炒櫛瓜",
    "番茄豆腐蝦仁煲",
    "清蒸鱈魚佐高麗菜",
    "黑胡椒牛肉彩椒炒",
    "洋蔥牛肉豆腐鍋",
    "低脂牛肉菇菇炒盤",
    "蒜香嫩煎里肌豬排",
    "泡菜豬里肌豆腐鍋",
    "青蔥豬里肌炒高麗菜",
    "涼拌雞絲小黃瓜",
    "雞胸肉蔬菜蛋炒花椰米",
    "鮪魚玉米生菜沙拉",
    "水煮雞胸肉佐地瓜",
    "香煎豆腐蔬菜盤",
    "日式豆腐漢堡排",
    "番茄牛肉蔬菜湯",
    "海鮮豆腐味噌湯麵",
    "櫛瓜蝦仁烘蛋",
    "雞胸肉咖哩花椰飯",
    "蒜香鯛魚豆芽盤",
    "照燒雞腿排佐生菜",
    "雞肉蔬菜卷餅",
    "和風牛肉洋蔥沙拉",
    "鮭魚酪梨沙拉碗",
    "高蛋白親子丼",
    "番茄雞肉豆腐燉鍋",
    "清炒雞胸菇菇義式風",
    "椒鹽杏鮑菇雞柳",
    "涼拌蒟蒻雞絲碗",
    "蔥鹽豬里肌佐青花菜",
]

st.title("🍽️ 減脂晚餐幸運轉盤")
st.caption("按下開始讓轉盤旋轉，再按停止決定今天的晚餐")

with st.expander("先看 36 道減脂料理", expanded=False):
    cols = st.columns(3)
    for i, recipe in enumerate(RECIPES):
        cols[i % 3].write(f"{i+1}. {recipe}")

# 把料理名稱安全轉成 JS 陣列字串
labels_js = "[" + ",".join([repr(x) for x in RECIPES]) + "]"

html_code = f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
    body {{
        margin: 0;
        padding: 0;
        background: #fff;
        font-family: Arial, sans-serif;
        text-align: center;
    }}
    .wrap {{
        width: 100%;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding-top: 8px;
    }}
    .pointer {{
        width: 0;
        height: 0;
        border-left: 18px solid transparent;
        border-right: 18px solid transparent;
        border-top: 34px solid red;
        margin-bottom: -8px;
        z-index: 10;
    }}
    .wheel-box {{
        position: relative;
        width: 700px;
        height: 700px;
        max-width: 95vw;
        max-height: 95vw;
    }}
    canvas {{
        width: 100%;
        height: 100%;
    }}
    .controls {{
        margin-top: 18px;
        display: flex;
        gap: 12px;
    }}
    button {{
        padding: 10px 20px;
        font-size: 18px;
        font-weight: bold;
        border: none;
        border-radius: 10px;
        cursor: pointer;
    }}
    .start {{ background: #16a34a; color: white; }}
    .stop {{ background: #dc2626; color: white; }}
    .result {{
        margin-top: 18px;
        font-size: 26px;
        font-weight: bold;
        color: #111827;
        min-height: 40px;
        padding: 0 12px;
    }}
    .hint {{
        margin-top: 8px;
        color: #6b7280;
        font-size: 14px;
    }}
</style>
</head>
<body>
<div class="wrap">
    <div class="pointer"></div>
    <div class="wheel-box">
        <canvas id="wheel" width="700" height="700"></canvas>
    </div>
    <div class="controls">
        <button class="start" onclick="startSpin()">開始</button>
        <button class="stop" onclick="stopSpin()">停止</button>
    </div>
    <div class="result" id="result">今晚吃什麼？</div>
    <div class="hint">紅色箭頭所指的料理，就是今天的晚餐</div>
</div>

<script>
const labels = {labels_js};
const canvas = document.getElementById('wheel');
const ctx = canvas.getContext('2d');
const resultEl = document.getElementById('result');

const n = labels.length;
const cx = canvas.width / 2;
const cy = canvas.height / 2;
const radius = 320;
const step = 2 * Math.PI / n;

let angle = 0;
let spinning = false;
let velocity = 0;
let decelerating = false;
let stopTarget = null;

function colorAt(i) {{
    const hue = Math.round((i * 360) / n);
    return `hsl(${{hue}}, 72%, 68%)`;
}}

function drawWheel() {{
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    for (let i = 0; i < n; i++) {{
        const start = angle + i * step - Math.PI / 2;
        const end = start + step;

        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.arc(cx, cy, radius, start, end);
        ctx.closePath();
        ctx.fillStyle = colorAt(i);
        ctx.fill();
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 2;
        ctx.stroke();

        ctx.save();
        ctx.translate(cx, cy);
        ctx.rotate(start + step / 2);
        ctx.textAlign = 'right';
        ctx.fillStyle = '#111111';
        ctx.font = 'bold 15px Arial';

        const text = labels[i];
        const textRadius = radius - 24;

        wrapTextOnArc(text, textRadius);
        ctx.restore();
    }}

    ctx.beginPath();
    ctx.arc(cx, cy, 55, 0, 2 * Math.PI);
    ctx.fillStyle = '#ffffff';
    ctx.fill();
    ctx.strokeStyle = '#d1d5db';
    ctx.lineWidth = 4;
    ctx.stroke();

    ctx.fillStyle = '#111827';
    ctx.font = 'bold 20px Arial';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('晚餐', cx, cy);
}}

function wrapTextOnArc(text, textRadius) {{
    const maxWidth = 170;
    const words = text.split('');
    let line = '';
    let lines = [];

    for (let i = 0; i < words.length; i++) {{
        const testLine = line + words[i];
        const metrics = ctx.measureText(testLine);
        if (metrics.width > maxWidth && line.length > 0) {{
            lines.push(line);
            line = words[i];
        }} else {{
            line = testLine;
        }}
    }}
    lines.push(line);

    const lineHeight = 18;
    const totalHeight = (lines.length - 1) * lineHeight;

    for (let j = 0; j < lines.length; j++) {{
        ctx.save();
        ctx.translate(textRadius, -totalHeight / 2 + j * lineHeight);
        ctx.rotate(Math.PI / 2);
        ctx.fillText(lines[j], 0, 0);
        ctx.restore();
    }}
}}

function getSelectedIndex() {{
    let normalized = angle % (2 * Math.PI);
    if (normalized < 0) normalized += 2 * Math.PI;

    const pointerAngle = 3 * Math.PI / 2;
    let adjusted = (pointerAngle - normalized) % (2 * Math.PI);
    if (adjusted < 0) adjusted += 2 * Math.PI;

    return Math.floor(adjusted / step) % n;
}}

function startSpin() {{
    if (spinning) return;
    spinning = true;
    decelerating = false;
    velocity = 0.32 + Math.random() * 0.12;
    resultEl.innerText = '轉盤旋轉中...';
}}

function stopSpin() {{
    if (!spinning || decelerating) return;
    decelerating = true;

    const finalIndex = Math.floor(Math.random() * n);
    const centerOfSlice = finalIndex * step + step / 2;
    const pointerAngle = 3 * Math.PI / 2;
    let targetAngle = pointerAngle - centerOfSlice;

    while (targetAngle < angle + 8 * Math.PI) {{
        targetAngle += 2 * Math.PI;
    }}
    stopTarget = targetAngle;
}}

function animate() {{
    if (spinning) {{
        if (decelerating && stopTarget !== null) {{
            const remaining = stopTarget - angle;
            if (remaining <= 0.01) {{
                angle = stopTarget;
                spinning = false;
                decelerating = false;
                velocity = 0;
                stopTarget = null;
                drawWheel();
                const idx = getSelectedIndex();
                resultEl.innerText = '今晚吃：' + labels[idx];
            }} else {{
                velocity = Math.max(0.02, remaining * 0.08);
                angle += velocity;
                drawWheel();
            }}
        }} else {{
            angle += velocity;
            drawWheel();
        }}
    }}
    requestAnimationFrame(animate);
}}

drawWheel();
animate();
</script>
</body>
</html>
"""

components.html(html_code, height=920, scrolling=False)

st.markdown("---")
st.subheader("如何執行")
st.code("""pip install streamlit\nstreamlit run app.py""", language="bash")

st.subheader("部署到 Streamlit Community Cloud")
st.write("1. 把這份程式存成 app.py")
st.write("2. 上傳到 GitHub 儲存庫")
st.write("3. 到 Streamlit Community Cloud 連結 GitHub 儲存庫")
st.write("4. 主程式選 app.py 後即可發佈")
