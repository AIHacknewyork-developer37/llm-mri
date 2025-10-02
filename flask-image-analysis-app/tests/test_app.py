import os
import unittest
from flask import Flask
from src.app import app

class FlaskImageAnalysisAppTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.app = app.test_client()
        cls.app.testing = True

    def test_upload_image(self):
        with open('uploads/test_image.jpg', 'wb') as f:
            f.write(os.urandom(1024))  # Create a dummy image file

        with open('uploads/test_image.jpg', 'rb') as f:
            response = self.app.post('/upload', data={'file': f})
        
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Analysis Result', response.data)

    def test_invalid_file_type(self):
        response = self.app.post('/upload', data={'file': (io.BytesIO(b'test'), 'test.txt')})
        self.assertEqual(response.status_code, 400)
        self.assertIn(b'Invalid file type', response.data)

if __name__ == '__main__':
    unittest.main()