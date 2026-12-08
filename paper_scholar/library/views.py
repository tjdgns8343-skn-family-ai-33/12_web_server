from django.http import Http404
from django.shortcuts import render

from . import paper_repository


def paper_list(request):
    keyword = request.GET.get('q', '').strip()
    return render(request, 'library/paper_list.html', {
        'papers': paper_repository.list_papers(keyword),
        'keyword': keyword,
    })


def paper_detail(request, paper_id):
    paper = paper_repository.get_paper(paper_id)
    if paper is None:
        raise Http404('논문을 찾을 수 없습니다.')
    return render(request, 'library/paper_detail.html', {'paper': paper})
