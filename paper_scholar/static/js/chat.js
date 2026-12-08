// PAPER BOT 화면: 질문을 fetch로 보내고, 받은 JSON으로 말풍선을 그린다.
const messages = document.getElementById('chat-messages');
const form = document.getElementById('chat-form');
const input = document.getElementById('chat-input');
const sendButton = document.getElementById('send-button');
const resetButton = document.getElementById('reset-button');
const statusText = document.getElementById('chat-status');
// csrf_token 태그가 만든 hidden input에서 토큰을 읽어 POST 헤더에 싣는다.
const csrfToken = form.querySelector('[name=csrfmiddlewaretoken]').value;

function addMessage(text, role) {
    const bubble = document.createElement('div');
    bubble.className = `message ${role}-message`;
    // textContent: 답변에 HTML 태그가 있어도 실행되지 않고 글자로만 보인다.
    bubble.textContent = text;
    messages.append(bubble);
    messages.scrollTop = messages.scrollHeight;
    return bubble;
}

function addSources(bubble, sources) {
    if (!sources.length) return;
    const list = document.createElement('ul');
    list.className = 'sources';
    for (const source of sources) {
        const item = document.createElement('li');
        item.textContent = `[${source.label}] ${source.title}`;
        list.append(item);
    }
    bubble.append(list);
}

function setBusy(busy, text = '') {
    sendButton.disabled = busy;
    resetButton.disabled = busy;
    input.readOnly = busy;
    statusText.textContent = text;
}

async function postForm(url, body) {
    const response = await fetch(url, {
        method: 'POST',
        headers: { 'X-CSRFToken': csrfToken },
        body,
    });
    // CSRF 실패(403)나 서버 오류(500)는 JSON이 아니라 HTML 페이지로 온다.
    if (!response.headers.get('content-type')?.includes('application/json')) {
        throw new Error(`서버 오류 (HTTP ${response.status})`);
    }
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || '요청을 처리하지 못했습니다.');
    return data;
}

async function sendMessage() {
    const query = input.value.trim();
    if (!query || sendButton.disabled) return;

    addMessage(query, 'user');
    input.value = '';
    setBusy(true, '생각하는 중입니다…');
    const started = Date.now();

    try {
        const body = new FormData();
        body.append('query', query);
        const data = await postForm(CHAT_URLS.api, body);
        const bubble = addMessage(data.response, 'bot');
        addSources(bubble, data.sources);
        setBusy(false, `응답 시간 ${((Date.now() - started) / 1000).toFixed(1)}초`);
    } catch (error) {
        addMessage(error.message, 'error');
        setBusy(false);
    }
    input.focus();
}

form.addEventListener('submit', (event) => {
    event.preventDefault();  // 기본 form 제출(페이지 새로고침)을 막고 JS로 보낸다.
    sendMessage();
});

input.addEventListener('keydown', (event) => {
    // 한글 조합 중(isComposing)의 Enter는 글자 확정용이라 전송하지 않는다.
    if (event.key === 'Enter' && !event.shiftKey && !event.isComposing) {
        event.preventDefault();
        sendMessage();
    }
});

resetButton.addEventListener('click', async () => {
    try {
        await postForm(CHAT_URLS.reset, new FormData());
        messages.replaceChildren();
        addMessage('새 대화를 시작했습니다.', 'bot');
        statusText.textContent = '';
    } catch (error) {
        statusText.textContent = error.message;
    }
});
