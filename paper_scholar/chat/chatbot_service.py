"""Paper_Scholar의 SupervisorChatbot을 한 번만 만들어 재사용한다."""
import threading

_chatbot = None
_lock = threading.Lock()


def _get_chatbot():
    # Streamlit의 @st.cache_resource 역할. 그래프 생성은 무거우니 첫 요청 때 한 번만 만든다.
    # runserver는 요청마다 스레드를 쓰므로 동시에 두 번 만들지 않도록 잠근다.
    global _chatbot
    with _lock:
        if _chatbot is None:
            from feature.supervisor_chatbot import SupervisorChatbot
            _chatbot = SupervisorChatbot()
    return _chatbot


def ask(query, thread_id):
    result = _get_chatbot().invoke(query, thread_id=thread_id)
    # LangGraph 결과에는 JSON으로 바꿀 수 없는 값도 섞여 있어 화면에 필요한 것만 고른다.
    sources = [
        {
            'label': source.get('label') or 'S?',
            'title': source.get('title') or source.get('paper_id') or '',
        }
        for source in result.get('sources') or []
    ]
    return {
        'response': str(result.get('response') or '응답을 생성하지 못했습니다.'),
        'sources': sources,
    }
