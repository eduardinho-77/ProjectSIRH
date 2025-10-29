# recruitment/tests.py
from django.test import TestCase
from django.urls import reverse
from .models import JobOpening
from django.contrib.auth.models import User

class JobOpeningPublicViewTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('testuser', password='password')
        self.published_job = JobOpening.objects.create(
            title="Developer", status=JobOpening.StatusType.PUBLISHED, created_by=self.user
        )
        self.draft_job = JobOpening.objects.create(
            title="Designer", status=JobOpening.StatusType.DRAFT, created_by=self.user
        )

    def test_job_list_view_shows_only_published(self):
        """Verifica que la lista pública solo muestra ofertas publicadas."""
        response = self.client.get(reverse('job_opening_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.published_job.title)
        self.assertNotContains(response, self.draft_job.title)

    def test_job_detail_view_for_draft_is_404(self):
        """Verifica que intentar acceder a un borrador devuelve 404."""
        response = self.client.get(reverse('job_opening_detail', args=[self.draft_job.pk]))
        self.assertEqual(response.status_code, 404)