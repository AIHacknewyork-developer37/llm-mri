document.addEventListener('DOMContentLoaded', function() {
    const uploadForm = document.getElementById('upload-form');
    const resultDiv = document.getElementById('result');

    uploadForm.addEventListener('submit', function(event) {
        event.preventDefault();

        const formData = new FormData(uploadForm);
        
        fetch('/upload', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                resultDiv.innerHTML = `<h2>Analysis Result:</h2><p>${data.result}</p>`;
            } else {
                resultDiv.innerHTML = `<h2>Error:</h2><p>${data.error}</p>`;
            }
        })
        .catch(error => {
            resultDiv.innerHTML = `<h2>Error:</h2><p>${error.message}</p>`;
        });
    });
});