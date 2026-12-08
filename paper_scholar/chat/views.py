import logging
import os
import uuid

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST

from . import chatbot_service

logger = logging.getLogger(__name__)
THREAD_KEY = 'chat_thread_id'


def _thread_id(request):
    # 대화를 이어가기 위한 thread_id를 Django 세션에 보관한다. (_05 세션 실습)
    # Streamlit의 st.session_state[THREAD_KEY] 역할이다.
    if THREAD_KEY not in request.session:
        request.session[THREAD_KEY] = f'web-{uuid.uuid4().hex[:8]}'
    return request.session[THREAD_KEY]


@require_GET
def chat_page(request):
    _thread_id(request)
    return render(request, 'chat/chat.html')


@require_POST
def chat_api(request):
    query = request.POST.get('query', '').strip()
    if not query or len(query) > 2000:
        return JsonResponse({'error': '질문은 1~2000자로 입력해 주세요.'}, status=400)
    if not os.environ.get('OPENAI_API_KEY'):
        return JsonResponse({'error': 'Paper_Scholar/.env에 OPENAI_API_KEY를 설정해 주세요.'}, status=503)
    try:
        result = chatbot_service.ask(query, _thread_id(request))
    except Exception:
        # 예외 원문에는 키나 경로가 섞일 수 있어 브라우저에는 보내지 않고 서버 로그에만 남긴다.
        logger.exception('챗봇 호출 실패')
        return JsonResponse({'error': '답변을 받지 못했습니다. 서버 로그를 확인해 주세요.'}, status=502)
    return JsonResponse(result)


@require_POST
def reset_chat(request):
    request.session[THREAD_KEY] = f'web-{uuid.uuid4().hex[:8]}'
    return JsonResponse({'ok': True})
