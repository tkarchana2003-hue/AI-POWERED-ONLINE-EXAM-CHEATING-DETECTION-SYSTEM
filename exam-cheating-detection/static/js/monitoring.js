class BrowserMonitor {
    constructor(options = {}) {
        this.examId = options.examId;
        this.onViolation = options.onViolation || (() => {});
        this.alertCooldown = 5000;
        this.lastAlertTime = {};
        this.startTime = Date.now();
        this.isFullScreen = false;

        this._init();
    }

    _init() {
        this._trackVisibility();
        this._trackFocus();
        this._trackCopyPaste();
        this._trackFullScreen();
        this._trackMouseActivity();
        this._trackKeyShortcuts();
    }

    _trackVisibility() {
        document.addEventListener('visibilitychange', () => {
            if (document.hidden) {
                this._reportViolation('TAB_SWITCH', 0.9);
            }
        });
    }

    _trackFocus() {
        window.addEventListener('blur', () => {
            this._reportViolation('WINDOW_BLUR', 0.8);
        });

        window.addEventListener('focus', () => {
            console.log('Window refocused');
        });
    }

    _trackCopyPaste() {
        document.addEventListener('copy', (e) => {
            this._reportViolation('COPY_PASTE', 0.7);
        });

        document.addEventListener('cut', (e) => {
            this._reportViolation('COPY_PASTE', 0.7);
        });

        document.addEventListener('paste', (e) => {
            this._reportViolation('COPY_PASTE', 0.7);
        });
    }

    _trackFullScreen() {
        document.addEventListener('fullscreenchange', () => {
            this.isFullScreen = !!document.fullscreenElement;
            if (!this.isFullScreen) {
                this._reportViolation('EXIT_FULLSCREEN', 0.6);
            }
        });
    }

    _trackMouseActivity() {
        let lastMove = Date.now();
        document.addEventListener('mousemove', () => {
            lastMove = Date.now();
        });

        setInterval(() => {
            if (Date.now() - lastMove > 30000 && document.visibilityState === 'visible') {
                this._reportViolation('NO_MOUSE_ACTIVITY', 0.4);
                lastMove = Date.now();
            }
        }, 5000);
    }

    _trackKeyShortcuts() {
        document.addEventListener('keydown', (e) => {
            if (
                (e.ctrlKey && e.key === 'c') ||
                (e.ctrlKey && e.key === 'v') ||
                (e.ctrlKey && e.key === 'x') ||
                (e.key === 'F12') ||
                (e.ctrlKey && e.shiftKey && e.key === 'I') ||
                (e.ctrlKey && e.shiftKey && e.key === 'J') ||
                (e.ctrlKey && e.key === 'u')
            ) {
                e.preventDefault();
                this._reportViolation('KEYBOARD_SHORTCUT', 0.7);
            }
        });

        document.addEventListener('contextmenu', (e) => {
            e.preventDefault();
            this._reportViolation('RIGHT_CLICK', 0.5);
        });
    }

    _reportViolation(type, severity) {
        const now = Date.now();
        if (now - (this.lastAlertTime[type] || 0) < this.alertCooldown) return;
        this.lastAlertTime[type] = now;

        this.onViolation({
            type: type,
            severity: severity,
            timestamp: new Date().toISOString(),
            timeElapsed: Math.floor((now - this.startTime) / 1000)
        });
    }

    enableFullScreen() {
        const el = document.documentElement;
        if (el.requestFullscreen) {
            el.requestFullscreen().catch(() => {});
        }
    }

    disableRightClick() {
        document.addEventListener('contextmenu', (e) => e.preventDefault());
    }

    lockKeys() {
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape' && document.fullscreenElement) {
                e.preventDefault();
            }
        });
    }
}

class WebcamCapture {
    constructor(videoElement, canvasElement, options = {}) {
        this.video = videoElement;
        this.canvas = canvasElement;
        this.interval = options.interval || 2000;
        this.onFrame = options.onFrame || (() => {});
        this.stream = null;
        this.intervalId = null;
        this.isRunning = false;
    }

    async start() {
        try {
            this.stream = await navigator.mediaDevices.getUserMedia({
                video: {
                    width: { ideal: 640 },
                    height: { ideal: 480 },
                    frameRate: { ideal: 15 }
                },
                audio: false
            });
            this.video.srcObject = this.stream;
            await this.video.play();
            this.isRunning = true;
            this._captureLoop();
            return true;
        } catch (err) {
            console.error('Webcam error:', err);
            return false;
        }
    }

    stop() {
        this.isRunning = false;
        if (this.intervalId) {
            clearInterval(this.intervalId);
            this.intervalId = null;
        }
        if (this.stream) {
            this.stream.getTracks().forEach(t => t.stop());
            this.stream = null;
        }
    }

    captureFrame() {
        this.canvas.width = this.video.videoWidth;
        this.canvas.height = this.video.videoHeight;
        const ctx = this.canvas.getContext('2d');
        ctx.drawImage(this.video, 0, 0);
        return this.canvas.toDataURL('image/jpeg', 0.8);
    }

    _captureLoop() {
        this.intervalId = setInterval(() => {
            if (!this.isRunning) return;
            const frame = this.captureFrame();
            this.onFrame(frame);
        }, this.interval);
    }
}


class ExamTimer {
    constructor(totalSeconds, displayElement, onExpire) {
        this.totalSeconds = totalSeconds;
        this.remaining = totalSeconds;
        this.display = displayElement;
        this.onExpire = onExpire || (() => {});
        this.intervalId = null;
    }

    start() {
        this._updateDisplay();
        this.intervalId = setInterval(() => {
            this.remaining--;
            this._updateDisplay();
            if (this.remaining <= 0) {
                this.stop();
                this.onExpire();
            }
        }, 1000);
    }

    stop() {
        if (this.intervalId) {
            clearInterval(this.intervalId);
            this.intervalId = null;
        }
    }

    _updateDisplay() {
        if (!this.display) return;
        const mins = Math.floor(this.remaining / 60);
        const secs = this.remaining % 60;
        this.display.textContent = `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;

        if (this.remaining < 300) {
            this.display.classList.add('warning');
        } else {
            this.display.classList.remove('warning');
        }
    }
}
