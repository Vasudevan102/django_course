from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import PostForm
from .models import Post


def post_list(request):
    qs = (
        Post.objects.select_related("author")
        .prefetch_related("tags")
        .filter(is_published=True)
    )
    page_obj = Paginator(qs, 10).get_page(request.GET.get("page"))
    return render(
        request,
        "posts/post_list.html",
        {"page_title": "Published Posts", "page_obj": page_obj, "posts": page_obj.object_list},
    )


def post_detail(request, pk):
    qs = Post.objects.select_related("author").prefetch_related("tags")
    post = get_object_or_404(qs, pk=pk)
    if not post.is_published and post.author != request.user:
        post = get_object_or_404(qs, pk=pk, is_published=True)
    return render(
        request,
        "posts/post_detail.html",
        {"page_title": post.title, "post": post},
    )


@login_required
def post_create(request):
    if request.method == "POST":
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            form.save_m2m()
            return redirect("posts:detail", pk=post.pk)
    else:
        form = PostForm()
    return render(
        request,
        "posts/post_form.html",
        {"page_title": "New Post", "form": form, "submit_label": "Create Post"},
    )


@login_required
def post_edit(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    if request.method == "POST":
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            return redirect("posts:detail", pk=post.pk)
    else:
        form = PostForm(instance=post)
    return render(
        request,
        "posts/post_form.html",
        {"page_title": f"Edit: {post.title}", "form": form, "submit_label": "Save Changes"},
    )


@login_required
def post_delete(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    if request.method == "POST":
        post.delete()
        return redirect("posts:list")
    return render(
        request,
        "posts/post_confirm_delete.html",
        {"page_title": f"Delete: {post.title}", "post": post},
    )


def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("posts:list")
    else:
        form = UserCreationForm()
    return render(
        request,
        "registration/signup.html",
        {"page_title": "Sign Up", "form": form},
    )


def api_post_list(request):
    qs = (
        Post.objects.select_related("author")
        .prefetch_related("tags")
        .filter(is_published=True)
    )
    data = [
        {
            "id": post.pk,
            "title": post.title,
            "body": post.body,
            "author": post.author.username,
            "tags": [tag.name for tag in post.tags.all()],
            "is_published": post.is_published,
            "created_at": post.created_at.isoformat(),
        }
        for post in qs
    ]
    return JsonResponse({"results": data})
