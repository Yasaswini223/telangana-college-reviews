import unittest
from app import app

class TelanganaCollegeReviewsTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_home_page(self):
        response = self.app.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Engineering College Reviews', response.data)

    def test_login_page(self):
        response = self.app.get('/login')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Welcome Back', response.data)

    def test_register_page(self):
        response = self.app.get('/register')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Create Account', response.data)

    def test_read_reviews_page(self):
        response = self.app.get('/reviews')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Telangana Engineering College Reviews', response.data)

    def test_college_profile_page(self):
        response = self.app.get('/college/1')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Sentiment Analysis Pie Chart', response.data)

    def test_sentiment_prediction(self):
        from app import predict_sentiment
        res = predict_sentiment("The faculty and placement cell are excellent!")
        self.assertEqual(res['sentiment'], 'Positive')

    def test_search_api(self):
        response = self.app.get('/api/colleges/search?q=ACE')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'ACE Engineering College', response.data)

if __name__ == '__main__':
    unittest.main()
