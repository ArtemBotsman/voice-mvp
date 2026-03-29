(function () {
    function getCookie(name) {
        const cookieValue = document.cookie
            .split("; ")
            .find((row) => row.startsWith(name + "="));
        return cookieValue ? decodeURIComponent(cookieValue.split("=")[1]) : null;
    }

    function setStatus(el, text, isError) {
        el.textContent = text;
        el.className = isError ? "small text-danger" : "small text-muted";
    }

    window.voiceRecorderInit = function voiceRecorderInit(config) {
        const startBtn = document.getElementById("start-recording");
        const stopBtn = document.getElementById("stop-recording");
        const uploadBtn = document.getElementById("upload-recording");
        const audioPreview = document.getElementById("audio-preview");
        const resultEl = document.getElementById("recognition-result");
        const statusEl = document.getElementById("status-message");

        let mediaRecorder = null;
        let chunks = [];
        let audioBlob = null;

        startBtn.addEventListener("click", async function () {
            try {
                const stream = await navigator.mediaDevices.getUserMedia({audio: true});
                mediaRecorder = new MediaRecorder(stream);
                chunks = [];

                mediaRecorder.ondataavailable = function (e) {
                    if (e.data.size > 0) {
                        chunks.push(e.data);
                    }
                };

                mediaRecorder.onstop = function () {
                    audioBlob = new Blob(chunks, {type: "audio/webm"});
                    audioPreview.src = URL.createObjectURL(audioBlob);
                    audioPreview.classList.remove("d-none");
                    uploadBtn.disabled = false;
                    setStatus(statusEl, "Запись готова к загрузке.", false);
                };

                mediaRecorder.start();
                startBtn.disabled = true;
                stopBtn.disabled = false;
                uploadBtn.disabled = true;
                setStatus(statusEl, "Идет запись...", false);
            } catch (err) {
                setStatus(statusEl, "Не удалось получить доступ к микрофону.", true);
            }
        });

        stopBtn.addEventListener("click", function () {
            if (mediaRecorder && mediaRecorder.state !== "inactive") {
                mediaRecorder.stop();
                mediaRecorder.stream.getTracks().forEach((track) => track.stop());
            }
            stopBtn.disabled = true;
            startBtn.disabled = false;
        });

        uploadBtn.addEventListener("click", async function () {
            if (!audioBlob) {
                setStatus(statusEl, "Сначала запишите аудио.", true);
                return;
            }

            const formData = new FormData();
            formData.append("audio", new File([audioBlob], "recording.webm", {type: "audio/webm"}));
            uploadBtn.disabled = true;
            setStatus(statusEl, "Загрузка и распознавание...", false);

            try {
                const response = await fetch(config.uploadUrl, {
                    method: "POST",
                    headers: {
                        "X-CSRFToken": getCookie("csrftoken")
                    },
                    body: formData
                });
                const responseText = await response.text();
                let data;
                try {
                    data = JSON.parse(responseText);
                } catch (e) {
                    throw new Error("Сервер вернул неожиданный ответ.");
                }
                if (!response.ok) {
                    throw new Error(data.error || "Ошибка загрузки.");
                }

                const base = config.detailBaseUrl.endsWith("/") ? config.detailBaseUrl : config.detailBaseUrl + "/";
                const detailUrl = base + data.record_id + "/";
                resultEl.textContent = JSON.stringify(data, null, 2) + "\nДетали: " + detailUrl;
                setStatus(statusEl, "Распознавание завершено.", false);
            } catch (err) {
                setStatus(statusEl, err.message || "Ошибка загрузки.", true);
            } finally {
                uploadBtn.disabled = false;
            }
        });
    };
})();
