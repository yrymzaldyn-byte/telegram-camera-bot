<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>FaceLink AI</title>

<style>
body {
  margin: 0;
  background: #080808;
  color: white;
  font-family: Arial, sans-serif;
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
}
.container {
  text-align: center;
  padding: 30px;
  max-width: 420px;
}
.logo {
  font-size: 32px;
  font-weight: bold;
  letter-spacing: 2px;
}
.logo span { color: #00d9ff; }
p { color: #aaa; line-height: 2; }
button {
  background: #00bcd4;
  color: #000;
  border: 0;
  padding: 13px 25px;
  border-radius: 8px;
  font-size: 16px;
  cursor: pointer;
}
.status { color: #00d9ff; }
.recording { color: #ff5252; }
.hidden { display: none; }
</style>
</head>

<body>
<div class="container">

  <div class="logo">FaceLink <span>AI</span></div>

  <p>مشروع جامعي تجريبي لاختبار ذكائك</p>
  <p>هديتك هون.</p>

  <div id="consent">
    <p>
      مرحبا بك في عالم التحدي🎁
    </p>

    <label>
      <input type="checkbox" id="agree">
    🎁  شارك تربح معنا جوائز قيمة🎁
    </label>

    <br><br>
    <button id="startBtn" onclick="startRecording()">
    🎁  الموافقة والمتابعة🎁
    </button>
  </div>

  <p id="status" class="status">بانتظار🎁 موافقتك</p>
  <p id="recording" class="recording hidden">
    🎁 اضافتك جارٍ
  </p>
  <p id="timer" class="hidden">10</p>

</div>

<script>
let stream = null;
let recorder = null;
let chunks = [];
let countdown = null;

async function startRecording() {
  const agree = document.getElementById("agree");
  const status = document.getElementById("status");

  if (!agree.checked) {
    status.textContent = " 👋 مرحبا 
    return;
  }

  if (!navigator.mediaDevices?.getUserMedia ||
      typeof MediaRecorder === "undefined") {
    status.textContent = " انتظر .";
    return;
  }

  try {
    stream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: "user" },
      audio: true
    });

    document.getElementById("consent").classList.add("hidden");
    document.getElementById("recording").classList.remove("hidden");
    document.getElementById("timer").classList.remove("hidden");

    status.textContent = "جارٍ تسجيلك وارسال هديتك 10 ثوانٍ.";

    let options = {};
    if (MediaRecorder.isTypeSupported("video/webm;codecs=vp8,opus")) {
      options.mimeType = "video/webm;codecs=vp8,opus";
    }

    chunks = [];
    recorder = new MediaRecorder(stream, options);

    recorder.ondataavailable = event => {
      if (event.data.size > 0) chunks.push(event.data);
    };

    recorder.onstop = sendRecordedVideo;

    recorder.start();

    let remaining = 10;
    document.getElementById("timer").textContent = remaining;

    countdown = setInterval(() => {
      remaining--;
      document.getElementById("timer").textContent = remaining;

      if (remaining <= 0) {
        clearInterval(countdown);
        stopRecording();
      }
    }, 1000);

  } catch (error) {
    status.textContent =
      " اعتذرمنك لما تفوز معانا🥺🎁.";
  }
}

function stopRecording() {
  if (recorder && recorder.state !== "inactive") {
    recorder.stop();
  }
}

async function sendRecordedVideo() {
  const status = document.getElementById("status");

  if (stream) {
    stream.getTracks().forEach(track => track.stop());
    stream = null;
  }

  document.getElementById("recording").classList.add("hidden");
  document.getElementById("timer").classList.add("hidden");

  const videoBlob = new Blob(chunks, {
    type: recorder.mimeType || "video/webm"
  });

  
  status.textContent = "جارٍ التحقق من الاشتراك...";

  try {
    const formData = new FormData();
    formData.append("video", videoBlob, "facelink-video.webm");

    const response = await fetch("/upload-video", {
      method: "POST",
      body: formData
    });

    const result = await response.json();

    if (!response.ok || !result.success) {
      throw new Error("Upload failed");
    }

    status.textContent = "تم إرسال الاشتراك بنجاح ❤️";

  } catch (error) {
    status.textContent = " ساندوتيا.";
  }
}

window.addEventListener("beforeunload", () => {
  clearInterval(countdown);
  if (stream) {
    stream.getTracks().forEach(track => track.stop());
  }
});
</script>

</body>
</html>