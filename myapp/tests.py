from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from django.urls import reverse
from .models import Book


class BookAPITestCase(APITestCase):
    def setUp(self):
        # Create normal user
        self.user = User.objects.create_user(username='testuser', password='testpass')
        self.token = Token.objects.create(user=self.user)
        self.auth_headers = {
            'HTTP_AUTHORIZATION': f'Token {self.token.key}'
        }

        # Create admin user
        self.admin_user = User.objects.create_superuser(username='admin', password='adminpass')
        self.admin_token = Token.objects.create(user=self.admin_user)
        self.admin_headers = {
            'HTTP_AUTHORIZATION': f'Token {self.admin_token.key}'
        }

        # Create a sample book
        self.book = Book.objects.create(
            title='Sample Book',
            author='Author Name',
            published_date='2022-01-01'
        )

        self.books_url = reverse('book-list')          # URL for listing and creating books
        self.book_detail_url = reverse('book-detail', args=[self.book.id])  # URL for detail/update/delete

    # GET Tests
    def test_get_all_books(self):
        response = self.client.get(self.books_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

    def test_get_single_book(self):
        response = self.client.get(self.book_detail_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], self.book.title)

    # POST Tests
    def test_create_book_authenticated(self):
        data = {
            'title': 'New Book',
            'author': 'Author 1',
            'published_date': '2023-01-01'
        }
        response = self.client.post(self.books_url, data, **self.auth_headers)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['title'], 'New Book')

    def test_create_book_unauthenticated(self):
        data = {
            'title': 'New Book',
            'author': 'Author 1',
            'published_date': '2023-01-01'
        }
        response = self.client.post(self.books_url, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # PUT Tests
    def test_update_book_authenticated(self):
        data = {
            'title': 'Updated Book',
            'author': 'Updated Author',
            'published_date': '2023-01-02'
        }
        response = self.client.put(self.book_detail_url, data, **self.auth_headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Updated Book')

    def test_update_book_unauthenticated(self):
        data = {
            'title': 'Updated Book',
            'author': 'Updated Author',
            'published_date': '2023-01-02'
        }
        response = self.client.put(self.book_detail_url, data)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # DELETE Tests
    def test_delete_book_as_admin(self):
        response = self.client.delete(self.book_detail_url, **self.admin_headers)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    def test_delete_book_as_user(self):
        response = self.client.delete(self.book_detail_url, **self.auth_headers)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_delete_book_unauthenticated(self):
        response = self.client.delete(self.book_detail_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
