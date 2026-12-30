from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Post, Tag

User = get_user_model()


class PostWorkflowTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user(username="alice", password="strongpassword123!")
        self.bob = User.objects.create_user(username="bob", password="strongpassword123!")
        self.tag_django = Tag.objects.create(name="django")
        self.tag_python = Tag.objects.create(name="python")

        self.pub_post = Post.objects.create(
            title="Alice Published",
            body="Published content.",
            is_published=True,
            author=self.alice,
        )
        self.pub_post.tags.add(self.tag_django, self.tag_python)

        self.draft_post = Post.objects.create(
            title="Alice Draft",
            body="Secret draft content.",
            is_published=False,
            author=self.alice,
        )

    def test_pages_routes_return_200(self):
        self.assertEqual(self.client.get(reverse("pages:home")).status_code, 200)
        self.assertEqual(self.client.get(reverse("pages:about")).status_code, 200)

    def test_post_list_shows_only_published(self):
        res = self.client.get(reverse("posts:list"))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, "Alice Published")
        self.assertNotContains(res, "Alice Draft")

    def test_post_detail_and_draft_protection(self):
        res_pub = self.client.get(reverse("posts:detail", args=[self.pub_post.pk]))
        self.assertEqual(res_pub.status_code, 200)

        res_draft_anon = self.client.get(reverse("posts:detail", args=[self.draft_post.pk]))
        self.assertEqual(res_draft_anon.status_code, 404)

        self.client.force_login(self.alice)
        res_draft_author = self.client.get(reverse("posts:detail", args=[self.draft_post.pk]))
        self.assertEqual(res_draft_author.status_code, 200)

    def test_create_requires_login_and_attaches_request_user(self):
        create_url = reverse("posts:create")
        self.assertEqual(self.client.get(create_url).status_code, 302)

        self.client.force_login(self.bob)
        res = self.client.post(
            create_url,
            {
                "title": "Bob Post",
                "body": "Trying to spoof author.",
                "is_published": True,
                "tags": [self.tag_django.pk],
                "author": self.alice.pk,  # must be ignored by server
            },
        )
        self.assertEqual(res.status_code, 302)
        created = Post.objects.get(title="Bob Post")
        self.assertEqual(created.author, self.bob)
        self.assertIn(self.tag_django, created.tags.all())

    def test_ownership_blocks_other_user_edit_and_delete(self):
        self.client.force_login(self.bob)
        self.assertEqual(
            self.client.get(reverse("posts:edit", args=[self.pub_post.pk])).status_code, 404
        )
        self.assertEqual(
            self.client.post(reverse("posts:delete", args=[self.pub_post.pk])).status_code, 404
        )
        self.assertTrue(Post.objects.filter(pk=self.pub_post.pk).exists())

    def test_author_can_edit_and_delete_own_post(self):
        self.client.force_login(self.alice)
        edit_res = self.client.post(
            reverse("posts:edit", args=[self.pub_post.pk]),
            {"title": "Alice Updated", "body": "New body", "is_published": True},
        )
        self.assertEqual(edit_res.status_code, 302)
        self.pub_post.refresh_from_db()
        self.assertEqual(self.pub_post.title, "Alice Updated")

        del_res = self.client.post(reverse("posts:delete", args=[self.pub_post.pk]))
        self.assertEqual(del_res.status_code, 302)
        self.assertFalse(Post.objects.filter(pk=self.pub_post.pk).exists())

    def test_pagination_limits_page_size(self):
        for i in range(12):
            Post.objects.create(
                title=f"Extra {i}",
                body="Body",
                is_published=True,
                author=self.alice,
            )
        res_p1 = self.client.get(reverse("posts:list"))
        res_p2 = self.client.get(reverse("posts:list") + "?page=2")
        self.assertEqual(len(res_p1.context["page_obj"]), 10)
        self.assertEqual(len(res_p2.context["page_obj"]), 3)  # 12 + 1 initial

    def test_post_list_prevents_n_plus_one_queries(self):
        for i in range(5):
            p = Post.objects.create(
                title=f"N1 Post {i}",
                body="Body",
                is_published=True,
                author=self.alice if i % 2 == 0 else self.bob,
            )
            p.tags.add(self.tag_django, self.tag_python)

        # 1 COUNT (paginator) + 1 SELECT posts JOIN author + 1 SELECT tags prefetch = 3 queries
        with self.assertNumQueries(3):
            res = self.client.get(reverse("posts:list"))
            self.assertEqual(res.status_code, 200)

    def test_api_post_list_returns_published_json(self):
        res = self.client.get(reverse("api_posts"))
        self.assertEqual(res.status_code, 200)
        payload = res.json()
        self.assertEqual(len(payload["results"]), 1)
        item = payload["results"][0]
        self.assertEqual(item["title"], "Alice Published")
        self.assertEqual(item["author"], "alice")
        self.assertEqual(set(item["tags"]), {"django", "python"})
